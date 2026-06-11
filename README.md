# path-to-engineering

Pilha de quatro agents especialistas + workflow gated para engenharia de
software assistida por IA. "LLM proposes, harness disposes": todo artefato é
proposta até passar o gate do seu estágio; verdicts num journal SHA-256
hash-chained; fail-closed por construção.

## A pilha (roteamento por granularidade)
| Nível | Pergunta                         | Agent                | Artefato |
|-------|----------------------------------|----------------------|----------|
| L1    | Como construímos e entregamos?   | process-advisor      | PROC-NNN |
| L2    | Como o sistema se estrutura?     | architecture-advisor | ADR-NNN  |
| L3    | Como o componente é desenhado?   | pattern-advisor      | PAT-NNN  |
| L4    | Como representamos? (C4/UML)     | diagram-architect    | ARC-NNN  |

## Layout
```
CLAUDE.md                   # system prompt do orquestrador (lido pelo Claude Code)
.claude/agents/*.md         # os quatro subagents (escopo de projeto)
workflow/workflow.yaml      # fonte de verdade: estágios S0..S5, gates, regras
harness/gate_workflow.py    # gate runner (predição = workflow.yaml; fail-closed)
artifacts/{proc,adr,pat,arc,...}/   # saídas numeradas, status PROPOSTO→APROVADO
journal/workflow.jsonl      # append-only, hash-chained — commitado, é a auditoria
examples/arc/               # pranchas L4 de referência (geradores + SVG)
```

## Uso no Claude Code
```bash
claude   # na raiz do repo — CLAUDE.md e .claude/agents/ carregam automaticamente
# delegação explícita:
#   Use the process-advisor subagent: "modelo de entrega para <projeto>"
#   Use the architecture-advisor subagent: "monolito vs microservices para <X>"
#   Use the pattern-advisor subagent: "Strategy ou Template Method aqui?"
#   Use the diagram-architect subagent: "C4 deployment view de <sistema>"
```

## Gates
```bash
python3 harness/gate_workflow.py --stage S1-process --artifact artifacts/proc/PROC-001.md
python3 harness/gate_workflow.py --verify-chain
```
Requisitos: python3 + pyyaml. Checks não-mecanizáveis entram como PENDING e
reprovam até satisfação explícita. Conflito entre níveis escala para cima.
Supersede é append-only — histórico nunca é editado.

## Roadmap (continuar no Claude Code)
- [ ] trigger-evals.json dos quatro agents (incluindo casos negativos de roteamento)
- [ ] Checks judged: protocolo de satisfação explícita (quem assina, como registra)
- [ ] Hook PostToolUse rodando gate_workflow.py em todo artifact escrito
- [ ] vocabulary_lint como check real (regex de pares canônicos)
- [ ] Integrar istio-mc-harness como caso S1→S5 completo de ponta a ponta

## Proveniência
Destilado de quatro leituras com correções de cânone embutidas: ESM cap.4
(UML como esboço) · GoF (inversão Strategy×Template Method corrigida) ·
iMasters (hierarquia estilo→padrão→design pattern) · UNISUL (espiral de Boehm
como gerador dirigido a risco; iterativo×interativo; SWEBOK → v4).
