#!/usr/bin/env python3
"""UML como esboço (ESM cap.4): sequência (cenário de um step) + atividades (processo de promoção)."""

INK = "#111827"; GRAY = "#6B7280"; LIGHT = "#F3F4F6"; PAPER = "#FFFFFF"
ACT = "#EFF6FF"; ACT_S = "#1D4ED8"   # leve acento nas ativações, redundante ao texto

# ════════════════════════ DIAGRAMA DE SEQUÊNCIA ════════════════════════
W, H = 1920, 1150
P = []
def add(s): P.append(s)

add(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="'Helvetica Neue', Inter, Arial, sans-serif">
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<defs>
  <marker id="call" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="10" markerHeight="10" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>
  <marker id="ret" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="11" markerHeight="11" orient="auto-start-reverse"><path d="M0,1 L9,5 L0,9" fill="none" stroke="{GRAY}" stroke-width="1.4"/></marker>
</defs>
<text x="80" y="64" font-size="24" font-weight="800" fill="{INK}">Diagrama de Sequência (UML) — cenário: execução de um step do canary</text>
<text x="80" y="92" font-size="13.5" fill="{GRAY}">Esboço (UML as sketch) · objetos e chamadas durante um ciclo "definir peso &#8594; analisar &#8594; verdict" · retornos irrelevantes omitidos</text>''')

lifelines = [
    ("rollouts : ArgoRollouts", 220),
    ("api : K8sAPIServer", 540),
    ("istiod : Istiod", 830),
    ("envoy : Sidecar", 1110),
    ("run : AnalysisRun", 1400),
    ("prom : Prometheus", 1690),
]
TOP, BOT = 140, 1060
for name, x in lifelines:
    add(f'<rect x="{x-115}" y="{TOP}" width="230" height="46" fill="{LIGHT}" stroke="{INK}" stroke-width="1.4"/>')
    add(f'<text x="{x}" y="{TOP+29}" font-size="14" font-weight="700" text-anchor="middle" fill="{INK}">{name}</text>')
    add(f'<line x1="{x}" y1="{TOP+46}" x2="{x}" y2="{BOT}" stroke="{GRAY}" stroke-width="1.2" stroke-dasharray="6 5"/>')

X = {n.split(" ")[0]: x for n, x in lifelines}
def activation(obj, y0, y1):
    x = X[obj]
    add(f'<rect x="{x-9}" y="{y0}" width="18" height="{y1-y0}" fill="{ACT}" stroke="{ACT_S}" stroke-width="1.3"/>')

def msg(a, b, y, label, ret=False, sub=""):
    xa, xb = X[a], X[b]
    off = 9 if xb > xa else -9
    style = f'stroke="{GRAY}" stroke-width="1.4" stroke-dasharray="6 4" marker-end="url(#ret)"' if ret \
        else f'stroke="{INK}" stroke-width="1.7" marker-end="url(#call)"'
    add(f'<line x1="{xa+off}" y1="{y}" x2="{xb-off}" y2="{y}" {style}/>')
    mx = (xa + xb) / 2
    col = GRAY if ret else INK
    w = "400" if ret else "700"
    add(f'<text x="{mx}" y="{y-9}" font-size="12.5" font-weight="{w}" text-anchor="middle" fill="{col}">{label}</text>')
    if sub:
        add(f'<text x="{mx}" y="{y+20}" font-size="11" text-anchor="middle" fill="{GRAY}">{sub}</text>')

def self_msg(obj, y, label):
    x = X[obj]
    add(f'<path d="M {x+9} {y} L {x+72} {y} L {x+72} {y+34} L {x+27} {y+34}" fill="none" stroke="{INK}" stroke-width="1.7" marker-end="url(#call)"/>')
    add(f'<rect x="{x+9}" y="{y+26}" width="18" height="30" fill="{ACT}" stroke="{ACT_S}" stroke-width="1.3"/>')
    add(f'<text x="{x+84}" y="{y+12}" font-size="12.5" font-weight="700" fill="{INK}">{label}</text>')

# ativações
activation("rollouts", 230, 1010)
activation("api",      258, 360)
activation("istiod",   392, 470)
activation("envoy",    424, 470)
activation("run",      520, 920)
activation("prom",     576, 640)
activation("prom",     688, 752)

# mensagens
msg("rollouts", "api",   258, "patchVirtualService(stable=90, canary=10)", sub="step corrente do Rollout")
msg("api", "rollouts",   330, "200 OK", ret=True)
msg("api", "istiod",     392, "&#171;notify&#187; watch: VirtualService alterado")
msg("istiod", "envoy",   424, "pushXDS(RDS/CDS/EDS)", sub="novos pesos por subset de versão")
msg("envoy", "istiod",   470, "ACK", ret=True)
msg("rollouts", "run",   520, "&#171;create&#187; AnalysisRun(backend-quality)")
msg("run", "prom",       576, "query(success-rate, version=v2)")
msg("prom", "run",       640, "0.994", ret=True)
msg("run", "prom",       688, "query(p99, version=v2)")
msg("prom", "run",       752, "312 ms", ret=True)
add(f'<text x="{X["run"]-100}" y="820" font-size="12" text-anchor="middle" fill="{GRAY}">loop 5 &#215; (intervalo 60 s) · failureLimit 1</text>')
add(f'<rect x="{X["run"]-190}" y="556" width="380" height="290" fill="none" stroke="{GRAY}" stroke-width="1.1" stroke-dasharray="4 4"/>')
add(f'<rect x="{X["run"]-190}" y="556" width="64" height="24" fill="{LIGHT}" stroke="{GRAY}" stroke-width="1.1"/>')
add(f'<text x="{X["run"]-158}" y="573" font-size="12" font-weight="700" text-anchor="middle" fill="{INK}">loop</text>')
msg("run", "rollouts",   920, "verdict = Successful", ret=True, sub="(Failed &#8658; rollouts aborta: canary=0)")
self_msg("rollouts", 960, "setWeight(próximo step)")

add(f'<text x="80" y="1108" font-size="12" fill="{GRAY}">Notação: linha tracejada = objeto inativo · retângulo sobre a linha = método em execução · seta cheia = chamada · seta tracejada = retorno (omitido quando void/irrelevante)</text>')
add('</svg>')
open('/home/claude/uml-sequencia.svg', 'w').write('\n'.join(P))

# ════════════════════════ DIAGRAMA DE ATIVIDADES ════════════════════════
W2, H2 = 1500, 1280
Q = []
def add2(s): Q.append(s)

add2(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W2} {H2}" font-family="'Helvetica Neue', Inter, Arial, sans-serif">
<rect width="{W2}" height="{H2}" fill="{PAPER}"/>
<defs>
  <marker id="flow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="10" markerHeight="10" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>
</defs>
<text x="80" y="64" font-size="24" font-weight="800" fill="{INK}">Diagrama de Atividades (UML) — processo de promoção do canary</text>
<text x="80" y="92" font-size="13.5" fill="{GRAY}">Esboço (UML as sketch) · ações, decisões com guardas, merge e nodos inicial/final</text>''')

CXL = 560   # coluna principal
CXR = 1130  # coluna do abort

def action(cx, cy, w, h, lines):
    add2(f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="{h/2}" fill="{LIGHT}" stroke="{INK}" stroke-width="1.6"/>')
    n = len(lines)
    for i, t in enumerate(lines):
        add2(f'<text x="{cx}" y="{cy + (i - (n-1)/2)*18 + 5}" font-size="13.5" text-anchor="middle" fill="{INK}">{t}</text>')

def diamond(cx, cy, w, h, label=""):
    add2(f'<path d="M {cx} {cy-h/2} L {cx+w/2} {cy} L {cx} {cy+h/2} L {cx-w/2} {cy} Z" fill="{PAPER}" stroke="{INK}" stroke-width="1.6"/>')
    if label:
        add2(f'<text x="{cx}" y="{cy+5}" font-size="12.5" font-weight="700" text-anchor="middle" fill="{INK}">{label}</text>')

def flow(x1, y1, x2, y2, pts=None, guard=None, gx=None, gy=None):
    d = f"M {x1} {y1} " + (" ".join(f"L {px} {py}" for px, py in pts) + " " if pts else "") + f"L {x2} {y2}"
    add2(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="1.6" marker-end="url(#flow)"/>')
    if guard:
        add2(f'<text x="{gx}" y="{gy}" font-size="12.5" font-weight="700" fill="{INK}">{guard}</text>')

# nodo inicial
add2(f'<circle cx="{CXL}" cy="150" r="11" fill="{INK}"/>')
flow(CXL, 161, CXL, 196)

action(CXL, 226, 430, 60, ["Implantar backend v2 (canary) com peso 0"])
flow(CXL, 256, CXL, 296)

# merge de entrada do loop
diamond(CXL, 322, 52, 52)
add2(f'<text x="{CXL+40}" y="312" font-size="11.5" fill="{GRAY}">merge</text>')
flow(CXL, 348, CXL, 384)

action(CXL, 418, 430, 68, ["Definir peso do step corrente", "w &#8712; {10, 25, 50}"])
flow(CXL, 452, CXL, 488)

action(CXL, 526, 430, 76, ["Executar AnalysisRun", "(success-rate &#8805; 99% · p99 &#8804; 500 ms · 5 &#215; 60 s)"])
flow(CXL, 564, CXL, 600)

# decisão: aprovada?
diamond(CXL, 656, 200, 110, "análise")
add2(f'<text x="{CXL}" y="678" font-size="12.5" font-weight="700" text-anchor="middle" fill="{INK}">aprovada?</text>')

# [reprovada] → coluna abort
flow(CXL+100, 656, CXR-215, 656, guard="[reprovada]", gx=CXL+130, gy=644)
action(CXR, 656, 430, 68, ["Abortar promoção:", "peso v2 = 0 · v1 = 100%"])
flow(CXR, 690, CXR, 736)
action(CXR, 770, 430, 60, ["Registrar verdict = FAIL no journal"])
flow(CXR, 800, CXR, 856)
add2(f'<circle cx="{CXR}" cy="878" r="14" fill="none" stroke="{INK}" stroke-width="2"/>')
add2(f'<circle cx="{CXR}" cy="878" r="8" fill="{INK}"/>')

# [aprovada] → decisão último step?
flow(CXL, 711, CXL, 752, guard="[aprovada]", gx=CXL+14, gy=740)
diamond(CXL, 812, 220, 110, "w era 50")
add2(f'<text x="{CXL}" y="834" font-size="12.5" font-weight="700" text-anchor="middle" fill="{INK}">(último gate)?</text>')

# [não] → loop de volta ao merge
flow(CXL-110, 812, CXL-26, 322, pts=[(250, 812), (250, 322)], guard="[não]", gx=CXL-200, gy=800)
# [sim] → promoção
flow(CXL, 867, CXL, 910, guard="[sim]", gx=CXL+14, gy=896)

action(CXL, 944, 430, 60, ["Promover: peso v2 = 100% (novo stable)"])
flow(CXL, 974, CXL, 1012)
action(CXL, 1046, 430, 60, ["Escalar v1 a zero · registrar no journal"])
flow(CXL, 1076, CXL, 1118)

add2(f'<circle cx="{CXL}" cy="1140" r="14" fill="none" stroke="{INK}" stroke-width="2"/>')
add2(f'<circle cx="{CXL}" cy="1140" r="8" fill="{INK}"/>')

add2(f'<text x="80" y="1236" font-size="12" fill="{GRAY}">Notação: &#9679; nodo inicial · retângulo arredondado = ação · losango = decisão (saídas com guardas) ou merge · &#9678; nodo final · sem forks/joins: o processo é sequencial por construção (fail-closed)</text>')
add2('</svg>')
open('/home/claude/uml-atividades.svg', 'w').write('\n'.join(Q))
print(f"SEQ {len(P)} · ACT {len(Q)}")
