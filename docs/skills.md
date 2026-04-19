# Skills del proyecto

## Propósito de este fichero

Este documento define las **skills reutilizables** que usarán los agentes del proyecto.
Las definiciones de agentes se encuentran en `docs/agent.md` y **solo referencian** estas skills.

## SK-01 · Consolidación de contexto y alcance
Unificar contexto del sistema existente, objetivo del proyecto, restricciones y dependencias.

## SK-02 · Modelado de arquitectura objetivo
Diseñar la arquitectura del copiloto y las fronteras con Pitstop.

## SK-03 · Mapeo API → tools
Convertir endpoints y operaciones del sistema actual en tools tipadas, seguras y coherentes.

## SK-04 · Diseño de UX conversacional y de plan
Diseñar una experiencia donde la IA explique, proponga y pida confirmación con claridad.

## SK-05 · Diseño de planificación, políticas y aprobaciones
Definir cómo se construyen planes, cómo se evalúan permisos y cómo se aprueban acciones sensibles.

## SK-06 · Implementación del orquestador backend
Construir el servicio que interpreta intención, resuelve contexto, ejecuta tools y rinde respuestas.

## SK-07 · Integración frontend del copiloto
Integrar el copiloto en la UI existente con vistas de conversación, plan y confirmación.

## SK-08 · Observabilidad y auditoría
Diseñar y aplicar trazabilidad completa de prompts, planes, tools, aprobaciones y resultados.

## SK-09 · QA, seguridad y validación
Probar el sistema en casos felices, bordes, errores, permisos y regresiones de comportamiento.

## SK-10 · Gestión de etapas, entrega y handoff
Coordinar avance por etapas, cerrar entregables y facilitar traspasos sin pérdida de contexto.

## SK-11 · Presupuesto y partición de contexto
Diseñar paquetes de contexto mínimos, con recuperación bajo demanda y compresión progresiva.

## SK-12 · Orquestación de subagentes
Definir cuándo crear subagentes, qué herramientas puede usar cada uno y cómo consolidar sus salidas.

## SK-13 · Contratos y desarrollo contract-first
Asegurar que tools, APIs internas y payloads se definen antes de su implementación.
