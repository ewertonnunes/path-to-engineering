#!/usr/bin/env python3
"""
gate_workflow.py — harness gate runner for the engineering workflow.

  PREDICTION: derived from workflow.yaml (required files/fields per stage).
  OBSERVATION: the artifact files on disk.
  VERDICT: PASS -> exit 0; anything else -> exit 1 (fail-closed).
  Every run appends a SHA-256 hash-chained entry to journal/workflow.jsonl.

Usage:
  gate_workflow.py --stage S1-process --artifact artifacts/proc/PROC-001.md
  gate_workflow.py --verify-chain
"""
import argparse, hashlib, json, pathlib, re, sys, datetime

try:
    import yaml
except ImportError:
    sys.exit("FATAL: pyyaml required (pip install pyyaml)")

ROOT = pathlib.Path(__file__).resolve().parent.parent
WF = ROOT / "workflow" / "workflow.yaml"
JOURNAL = ROOT / "journal" / "workflow.jsonl"


def load_stage(stage_id: str) -> dict:
    wf = yaml.safe_load(WF.read_text())
    for s in wf["stages"]:
        if s["id"] == stage_id:
            return s
    sys.exit(f"FATAL: stage {stage_id} not in workflow.yaml")


def parse_frontmatter(path: pathlib.Path) -> dict:
    """Markdown frontmatter (--- yaml ---) or '# key:' style fields."""
    text = path.read_text()
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    if m:
        try:
            return yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError:
            return {}
    # fallback: 'Key: value' lines anywhere in the doc (charter style)
    fields = {}
    for line in text.splitlines():
        km = re.match(r"^\s*([A-Za-z_ ]{2,30}):\s+(.+)$", line)
        if km:
            fields[km.group(1).strip().lower().replace(" ", "_")] = km.group(2).strip()
    return fields


def run_checks(stage: dict, artifact: pathlib.Path) -> list[dict]:
    checks_out = []
    fm = parse_frontmatter(artifact) if artifact.exists() else {}

    def rec(name, expected, observed, ok):
        checks_out.append({"check": name, "expected": expected,
                           "observed": observed, "pass": bool(ok)})

    for check in stage.get("gate", {}).get("checks", []):
        if isinstance(check, dict):
            key, val = next(iter(check.items()))
        else:
            key, val = check, True

        if key == "file_exists":
            rec(key, "artifact file present", str(artifact), artifact.exists())
        elif key == "frontmatter_has":
            missing = [f for f in val if f.lower() not in {k.lower() for k in fm}]
            rec(key, f"fields {val}", f"missing {missing or 'none'}", not missing)
        elif key == "field_not_empty":
            v = next((fm[k] for k in fm if k.lower() == str(val).lower()), None)
            rec(key, f"{val} non-empty", repr(v)[:60], bool(v))
        elif key == "status_in":
            st = next((fm[k] for k in fm if k.lower() == "status"), "")
            rec(key, f"status in {val}", str(st), str(st).split()[0] in val if st else False)
        elif key == "options_count_min":
            body = artifact.read_text() if artifact.exists() else ""
            n = len(re.findall(r"^#{2,3}\s*Op(?:ç|c)[aã]o|^\s*-\s*\*\*Op", body, re.M | re.I))
            rec(key, f">= {val} options", f"{n} found", n >= int(val))
        else:
            # checks that need human/agent judgment or external execution are
            # recorded as PENDING and FAIL closed until satisfied explicitly
            rec(key, "external/judged check", "PENDING (fail-closed)", False)
    return checks_out


def journal_append(entry: dict) -> str:
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    prev = "0" * 64
    if JOURNAL.exists():
        lines = JOURNAL.read_text().strip().splitlines()
        if lines:
            prev = json.loads(lines[-1])["entry_hash"]
    entry["prev_hash"] = prev
    payload = json.dumps(entry, sort_keys=True, separators=(",", ":"))
    entry["entry_hash"] = hashlib.sha256(payload.encode()).hexdigest()
    with JOURNAL.open("a") as f:
        f.write(json.dumps(entry, sort_keys=True) + "\n")
    return entry["entry_hash"]


def verify_chain() -> int:
    if not JOURNAL.exists():
        print("chain: empty (valid)"); return 0
    prev = "0" * 64
    for i, line in enumerate(JOURNAL.read_text().strip().splitlines(), 1):
        e = json.loads(line)
        h = e.pop("entry_hash")
        if e.get("prev_hash") != prev:
            print(f"CHAIN BROKEN at entry {i}"); return 1
        calc = hashlib.sha256(json.dumps(e, sort_keys=True,
                              separators=(",", ":")).encode()).hexdigest()
        if calc != h:
            print(f"HASH MISMATCH at entry {i}"); return 1
        prev = h
    print(f"chain: VALID ({i} entries)")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage")
    ap.add_argument("--artifact")
    ap.add_argument("--verify-chain", action="store_true")
    args = ap.parse_args()

    if args.verify_chain:
        return verify_chain()
    if not (args.stage and args.artifact):
        ap.error("--stage and --artifact required (or --verify-chain)")

    stage = load_stage(args.stage)
    artifact = pathlib.Path(args.artifact)
    checks = run_checks(stage, artifact)
    verdict = "PASS" if checks and all(c["pass"] for c in checks) else "FAIL"
    entry = {
        "ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "stage": args.stage,
        "artifact": str(artifact),
        "checks": checks,
        "verdict": verdict,
    }
    h = journal_append(entry)
    for c in checks:
        print(f"  {'✓' if c['pass'] else '✗'} {c['check']}: "
              f"expected {c['expected']} | observed {c['observed']}")
    print(f"[gate:{args.stage}] verdict={verdict} journal={h[:12]}…")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
