#!/usr/bin/env python3
"""C4 deployment + dynamic — prancha de arquitetura com disciplina de notação."""

W, H = 1920, 1250
P = []
def add(s): P.append(s)

INK    = "#1F2937"; MUTED = "#6B7280"; FAINT = "#9CA3AF"
C_FILL = "#EAF1FB"; C_STK  = "#2563EB"; C_TXT = "#1E3A8A"   # container instance
I_FILL = "#F1F5F9"; I_STK  = "#64748B"                       # infrastructure node
R_STK  = "#7C3AED"                                           # k8s resource
TEAL   = "#0F766E"; AMBER  = "#B45309"; ROSE = "#BE123C"

add(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="'Helvetica Neue', Inter, 'Segoe UI', Arial, sans-serif">
<rect width="{W}" height="{H}" fill="#FCFCFA"/>
<defs>
  <marker id="solid" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>
  <marker id="ctrl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{C_STK}"/></marker>
  <marker id="tel" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{MUTED}"/></marker>
  <marker id="ver" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{ROSE}"/></marker>
</defs>''')

# ───────────── TITLE BLOCK (prancha) ─────────────
add(f'''<rect x="60" y="36" width="1800" height="92" fill="#FFFFFF" stroke="{INK}" stroke-width="1.4"/>
<line x1="1180" y1="36" x2="1180" y2="128" stroke="{INK}" stroke-width="1"/>
<text x="84" y="70" font-size="22" font-weight="800" fill="{INK}">Deployment + Dynamic [C4] — Canary por versão com promoção gated por análise</text>
<text x="84" y="100" font-size="13" fill="{MUTED}">Escopo: sistema backend em PRODUÇÃO · mesh Istio multi-primary/multi-network · entrega progressiva via Argo Rollouts</text>''')
meta = [("DOC", "ARC-MESH-001"), ("VERSÃO", "1.0"), ("DATA", "2026-06-11"), ("STATUS", "PROPOSTO")]
for i, (k, v) in enumerate(meta):
    x = 1200 + i * 165
    add(f'<text x="{x}" y="64" font-size="10.5" letter-spacing="1.5" fill="{FAINT}">{k}</text>')
    add(f'<text x="{x}" y="88" font-size="13.5" font-weight="700" fill="{INK}">{v}</text>')
add(f'''<line x1="1180" y1="98" x2="1860" y2="98" stroke="#E5E7EB" stroke-width="1"/>
<text x="1200" y="118" font-size="11.5" fill="{MUTED}">Notação: C4 model (deployment + dynamic) · setas numeradas = sequência de runtime</text>''')

# ───────────── helpers ─────────────
def boundary(x, y, w, h, label, sub="", stroke=FAINT, dash="8 6"):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" stroke="{stroke}" stroke-width="1.4" stroke-dasharray="{dash}"/>')
    add(f'<text x="{x+16}" y="{y+26}" font-size="13" font-weight="700" fill="{INK}">{label}</text>')
    if sub:
        add(f'<text x="{x+16}" y="{y+44}" font-size="11" fill="{MUTED}">{sub}</text>')

def box(x, y, w, h, name, kind, desc, fill=C_FILL, stroke=C_STK, txt=C_TXT, dash="", tag=None, tagcol=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.6"{d}/>')
    add(f'<text x="{x+w/2}" y="{y+26}" font-size="14" font-weight="800" text-anchor="middle" fill="{txt}">{name}</text>')
    add(f'<text x="{x+w/2}" y="{y+44}" font-size="10.5" text-anchor="middle" fill="{MUTED}">{kind}</text>')
    for i, line in enumerate(desc):
        add(f'<text x="{x+w/2}" y="{y+64+i*16}" font-size="11" text-anchor="middle" fill="{INK}">{line}</text>')
    if tag:
        tw = 9 * len(tag) + 18
        add(f'<rect x="{x+w-tw-10}" y="{y+10}" width="{tw}" height="20" rx="10" fill="{tagcol}"/>')
        add(f'<text x="{x+w-tw/2-10}" y="{y+24}" font-size="10.5" font-weight="700" text-anchor="middle" fill="#FFFFFF">{tag}</text>')

def num(cx, cy, n, col=INK):
    add(f'<circle cx="{cx}" cy="{cy}" r="12" fill="#FFFFFF" stroke="{col}" stroke-width="1.6"/>')
    add(f'<text x="{cx}" y="{cy+4.5}" font-size="12" font-weight="800" text-anchor="middle" fill="{col}">{n}</text>')

def lbl(x, y, lines, col=INK, anchor="start"):
    for i, t in enumerate(lines):
        w = "700" if i == 0 else "400"
        add(f'<text x="{x}" y="{y+i*15}" font-size="11" font-weight="{w}" text-anchor="{anchor}" fill="{col}">{t}</text>')

# ───────────── BOUNDARY: PRODUÇÃO ─────────────
boundary(60, 158, 1800, 872, "Ambiente de deployment: PRODUÇÃO", 
         "Service mesh: mesh1 [Istio 1.26 · multi-primary · multi-network] · root CA compartilhada", stroke="#6B7280")

# ───────────── CLUSTER A ─────────────
boundary(96, 214, 768, 792, "Deployment node: cluster-a", "[Kubernetes · EKS] · network-a · papel: origem do tráfego", stroke=FAINT)

boundary(124, 268, 712, 166, "Namespace: argo-rollouts", stroke="#C4B5FD", dash="4 4")
box(146, 304, 320, 112, "Argo Rollouts", "[Container: controller · Go]",
    ["Orquestra steps de peso 10→25→50→100;", "pausa e cria AnalysisRun a cada step;", "promove ou aborta conforme verdict"])
box(504, 304, 310, 112, "AnalysisRun", "[Recurso K8s: de AnalysisTemplate]",
    ["success-rate v2 &#8805; 99%", "p99 &#8804; 500 ms", "janela 5 &#215; 60 s · failureLimit 1"],
    fill="#FFFFFF", stroke=R_STK, txt="#5B21B6", dash="5 4")

boundary(124, 462, 712, 166, "Namespace: istio-system", stroke="#C4B5FD", dash="4 4")
box(146, 498, 320, 112, "istiod", "[Container: control plane Istio]",
    ["Compila VirtualService/DestinationRule;", "descobre endpoints remotos B/C", "(remote secrets) e injeta no EDS"])
box(504, 498, 310, 112, "Prometheus", "[Container: TSDB]",
    ["Coleta métricas Envoy:", "istio_requests_total,", "istio_request_duration_ms"])

boundary(124, 656, 712, 322, "Namespace: app", stroke="#C4B5FD", dash="4 4")
boundary(146, 706, 668, 244, "Pod: client (réplicas &#215;N)", stroke=FAINT, dash="3 4")
box(176, 760, 280, 150, "app", "[Container: aplicação cliente]",
    ["Chama backend.app:8080;", "desconhece versões e clusters", "(transparência do mesh)"])
box(506, 760, 280, 150, "Envoy sidecar", "[Container: proxy L7]",
    ["Aplica VS/DR recebidos via xDS;", "divide tráfego por subset de versão;", "origina mTLS com SNI por subset"])

# ───────────── CLUSTER B (STABLE) ─────────────
boundary(906, 214, 944, 380, "Deployment node: cluster-b", "[Kubernetes · EKS] · network-b", stroke=FAINT)
box(936, 290, 290, 128, "eastwest-gateway", "[Infra: Envoy LB · NLB]",
    ["TLS :15443 AUTO_PASSTHROUGH;", "roteia por SNI sem terminar TLS", "(mTLS preservado fim-a-fim)"],
    fill=I_FILL, stroke=I_STK, txt=INK)
boundary(1262, 268, 560, 300, "Namespace: app", stroke="#C4B5FD", dash="4 4")
box(1288, 318, 508, 128, "backend &#215;3", "[Container: serviço · Spring Boot]",
    ["labels: app=backend, version=v1;", "subset stable no DestinationRule;", "recebe 90% do tráfego neste step"],
    tag="STABLE · v1", tagcol=TEAL)
add(f'<text x="1288" y="486" font-size="11" fill="{MUTED}">Service: backend.app.svc.cluster.local :8080 · exportado ao mesh via gateway</text>')

# ───────────── CLUSTER C (CANARY) ─────────────
boundary(906, 626, 944, 380, "Deployment node: cluster-c", "[Kubernetes · EKS] · network-c", stroke=FAINT)
box(936, 702, 290, 128, "eastwest-gateway", "[Infra: Envoy LB · NLB]",
    ["TLS :15443 AUTO_PASSTHROUGH;", "roteia por SNI sem terminar TLS", "(mTLS preservado fim-a-fim)"],
    fill=I_FILL, stroke=I_STK, txt=INK)
boundary(1262, 680, 560, 300, "Namespace: app", stroke="#C4B5FD", dash="4 4")
box(1288, 730, 508, 128, "backend &#215;1", "[Container: serviço · Spring Boot]",
    ["labels: app=backend, version=v2;", "subset canary no DestinationRule;", "recebe 10% do tráfego neste step"],
    tag="CANARY · v2", tagcol=AMBER)
add(f'<text x="1288" y="898" font-size="11" fill="{MUTED}">Mesma identidade de Service · isolamento por labels de versão, não por endpoint</text>')

# ───────────── RELACIONAMENTOS (dynamic) ─────────────
# 1: Rollouts → istiod (via API server)
add(f'<path d="M 306 416 L 306 498" stroke="{C_STK}" stroke-width="1.8" stroke-dasharray="7 5" fill="none" marker-end="url(#ctrl)"/>')
num(306, 456, 1, C_STK); lbl(326, 452, ["atualiza VirtualService/DR", "[HTTPS · API server K8s] — pesos por subset"], C_TXT)

# 2: istiod → Envoy (xDS)
add(f'<path d="M 398 610 L 398 678 L 646 678 L 646 760" stroke="{C_STK}" stroke-width="1.8" stroke-dasharray="7 5" fill="none" marker-end="url(#ctrl)"/>')
num(522, 678, 2, C_STK); lbl(542, 674, ["push de configuração", "[xDS · gRPC :15012]"], C_TXT)

# 3: app → Envoy
add(f'<path d="M 456 835 L 506 835" stroke="{INK}" stroke-width="2" fill="none" marker-end="url(#solid)"/>')
num(481, 812, 3); lbl(420, 940, ["chama backend.app :8080 [HTTP · localhost]"], INK)

# 4a: Envoy → ew-gw B (90%)
add(f'<path d="M 786 800 L 876 800 L 876 354 L 936 354" stroke="{TEAL}" stroke-width="4" fill="none" marker-end="url(#solid)"/>')
num(876, 560, "4a", TEAL); lbl(806, 528, ["weight 90%", "[TLS :15443 · SNI subset stable]"], TEAL, "start")
# entrega B
add(f'<path d="M 1226 354 L 1288 354" stroke="{TEAL}" stroke-width="2.4" fill="none" marker-end="url(#solid)"/>')
lbl(1230, 332, ["passthrough"], MUTED)

# 4b: Envoy → ew-gw C (10%)
add(f'<path d="M 786 870 L 902 870 L 902 766 L 936 766" stroke="{AMBER}" stroke-width="2" fill="none" marker-end="url(#solid)"/>')
num(902, 822, "4b", AMBER); lbl(820, 912, ["weight 10%", "[TLS :15443 · SNI subset canary]"], AMBER, "start")
# entrega C
add(f'<path d="M 1226 766 L 1288 766" stroke="{AMBER}" stroke-width="2" fill="none" marker-end="url(#solid)"/>')
lbl(1230, 744, ["passthrough"], MUTED)

# 5: telemetria → Prometheus
add(f'<path d="M 1288 446 L 1180 446 L 1180 612 L 880 612 L 880 580 L 814 580" stroke="{MUTED}" stroke-width="1.4" stroke-dasharray="2 4" fill="none" marker-end="url(#tel)"/>')
add(f'<path d="M 1288 858 L 1240 858 L 1240 612" stroke="{MUTED}" stroke-width="1.4" stroke-dasharray="2 4" fill="none"/>')
num(1180, 530, 5, MUTED); lbl(1062, 576, ["scrape de métricas", "[HTTP :15090 · Envoy stats]"], MUTED)

# 6: AnalysisRun → Prometheus
add(f'<path d="M 659 416 L 659 498" stroke="{R_STK}" stroke-width="1.8" stroke-dasharray="7 5" fill="none" marker-end="url(#ctrl)"/>')
num(659, 456, 6, R_STK); lbl(679, 452, ["consulta métricas do canary", "[PromQL · HTTP :9090]"], "#5B21B6")

# 7: AnalysisRun → Rollouts (verdict)
add(f'<path d="M 659 304 L 659 252 L 306 252 L 306 304" stroke="{ROSE}" stroke-width="1.8" fill="none" marker-end="url(#ver)"/>')
num(482, 252, 7, ROSE); lbl(502, 248, ["verdict: Successful &#8658; próximo step · Failed &#8658; abort (v2&#8594;0)"], ROSE)

# ───────────── LEGENDA ─────────────
add(f'<rect x="60" y="1054" width="1800" height="148" fill="#FFFFFF" stroke="{INK}" stroke-width="1.2"/>')
add(f'<text x="84" y="1082" font-size="12" letter-spacing="2" font-weight="700" fill="{INK}">LEGENDA</text>')

# elementos
add(f'<rect x="84" y="1098" width="26" height="18" rx="4" fill="{C_FILL}" stroke="{C_STK}" stroke-width="1.4"/>')
add(f'<text x="120" y="1112" font-size="11.5" fill="{INK}">Container (unidade de software executável)</text>')
add(f'<rect x="84" y="1126" width="26" height="18" rx="4" fill="{I_FILL}" stroke="{I_STK}" stroke-width="1.4"/>')
add(f'<text x="120" y="1140" font-size="11.5" fill="{INK}">Nó de infraestrutura (load balancer / gateway)</text>')
add(f'<rect x="84" y="1154" width="26" height="18" rx="4" fill="#FFFFFF" stroke="{R_STK}" stroke-width="1.4" stroke-dasharray="4 3"/>')
add(f'<text x="120" y="1168" font-size="11.5" fill="{INK}">Recurso Kubernetes (declarativo, não-executável)</text>')

add(f'<rect x="520" y="1098" width="26" height="18" rx="4" fill="none" stroke="{FAINT}" stroke-width="1.4" stroke-dasharray="8 6"/>')
add(f'<text x="556" y="1112" font-size="11.5" fill="{INK}">Boundary de deployment (ambiente / cluster / namespace / pod)</text>')
add(f'<text x="520" y="1140" font-size="11.5" fill="{INK}"><tspan font-weight="700">1..7</tspan>  sequência dinâmica de runtime (C4 dynamic)</text>')
add(f'<text x="520" y="1168" font-size="11.5" fill="{INK}">Cores são redundantes ao texto: <tspan fill="{TEAL}" font-weight="700">teal = stable/v1</tspan> · <tspan fill="{AMBER}" font-weight="700">âmbar = canary/v2</tspan></text>')

# linhas
add(f'<line x1="1080" y1="1106" x2="1140" y2="1106" stroke="{INK}" stroke-width="2.4" marker-end="url(#solid)"/>')
add(f'<text x="1152" y="1110" font-size="11.5" fill="{INK}">Tráfego de dados síncrono (espessura &#8733; peso) · rótulo = [protocolo · porta]</text>')
add(f'<line x1="1080" y1="1134" x2="1140" y2="1134" stroke="{C_STK}" stroke-width="1.8" stroke-dasharray="7 5" marker-end="url(#ctrl)"/>')
add(f'<text x="1152" y="1138" font-size="11.5" fill="{INK}">Plano de controle / configuração (xDS, API server, PromQL)</text>')
add(f'<line x1="1080" y1="1162" x2="1140" y2="1162" stroke="{MUTED}" stroke-width="1.4" stroke-dasharray="2 4" marker-end="url(#tel)"/>')
add(f'<text x="1152" y="1166" font-size="11.5" fill="{INK}">Telemetria (scrape passivo de métricas)</text>')

add(f'<text x="84" y="1232" font-size="11" fill="{FAINT}">Omitido por escopo (vide ARC-MESH-002): remote secrets bootstrap, CA compartilhada, ingress externo, HPA. Decisões registradas em ADR-014 (canary cross-cluster) e ADR-015 (AnalysisTemplate como gate).</text>')

add('</svg>')
open('/home/claude/c4-sheet.svg', 'w').write('\n'.join(P))
print(f"GENERATED {len(P)}")
