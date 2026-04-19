# 14 · Subagentes y protocolo de orquestación

## Objetivo

Definir una topología de subagentes que permita escalar el sistema sin saturar contexto ni mezclar responsabilidades.

## Principio

Los subagentes no son asistentes libres. Son trabajadores especializados con:
- inputs acotados,
- tools permitidas,
- formato de salida estricto,
- presupuesto de contexto limitado.

## Subagentes recomendados

- **Intent & Triage Agent**
- **Context Builder Agent**
- **Planner Agent**
- **Safety & Policy Agent**
- **Domain Executor Agent**
- **Summarizer & Presenter Agent**

## Reglas

1. El planner no llama tools directamente.
2. El executor no redefine el plan.
3. El safety agent no inventa políticas.
4. El summarizer no cambia hechos.
5. Ningún subagente comparte memoria implícita.
