---
id: PROC-001
status: PROPOSTO
forces: volatilidade alta, custo de release recuperável, feedback semanal
model: iterativo-incremental (trunk-based + CI/CD) com spikes espirais
cadence: ciclos de 1 semana; incremento = fatia operacional em produção
gates: pre-merge (testes+lint), pre-release (canary 10/25/50 + AnalysisRun)
abort_policy: AnalysisRun Failed => peso 0 e rollback; spike sem resposta em 2 ciclos => kill
flip_conditions: ">3 times ou >2 conflitos de deploy/semana => extrair por seams"
---
# PROC-001: modelo de entrega — harness-rag
