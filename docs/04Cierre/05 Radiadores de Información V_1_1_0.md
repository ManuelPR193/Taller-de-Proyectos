[← Volver al README principal](../../README.md)

# 05. Radiadores de Información

**Proyecto:** EcoLogística Huancayo  | **Marco:** Scrum con seguimiento híbrido  | **Corte:** 04/12/2026  | **Versión:** 1.1.0

## 1. Propósito

Los radiadores permiten que el equipo visualice el trabajo y detecte bloqueos sin depender únicamente de reuniones. En este cierre se separan los datos que aparecen en los informes de sprint de los artefactos originales que deben exportarse desde Jira. El repositorio contiene información cuantitativa suficiente para reconstruir el avance acumulado de Sprints 1–3, pero no contiene capturas verificables de todos los radiadores exigidos.

## 2. Burndown Chart — trabajo restante

**Estado de la evidencia:** No registrado como captura original de Jira. Los informes revisados no contienen una serie diaria de trabajo restante ni estimaciones por día.

El Burndown oficial debe mostrar, para cada día del sprint, el trabajo pendiente y la línea ideal. Con los datos actuales no se puede reconstruir esa curva sin inventar puntos diarios. Como referencia de cierre, S1 inició con 27 SP comprometidos y reportó 14 SP completados; S2 registró 18/18 y S3 28/28. Estos totales no permiten conocer el ritmo diario ni la fecha en que cada historia pasó a Done.

**Análisis:** el Sprint 1 terminó con 13 SP menos de los comprometidos; en S2 y S3 se alcanzó el total comprometido reportado. Para el siguiente proyecto, actualizar el tablero a diario y exportar el gráfico al cerrar cada iteración.

## 3. Burnup Chart — trabajo completado y cambios de alcance

![Flujo acumulado de SP reconstruido](evidencias/flujo_acumulado_sp.svg)

**Nota:** gráfico reconstruido desde informes de sprint, no exportación Jira. Acumulado conocido: 73 SP comprometidos y 60 SP completados al finalizar S3. No se incluyen Sprint 4 ni cambios diarios de alcance, porque no están registrados.

**Análisis:** el gráfico permite ver la diferencia acumulada de 13 SP, originada en S1. Para convertirlo en Burnup completo se requiere la evolución del alcance total por fecha y el historial de historias añadidas/eliminadas.

## 4. Task Board / Kanban

**Estado de la evidencia:** la documentación de planificación describe las columnas To Do, In Progress, In Review/QA y Done. No se adjunta una captura del tablero Jira con tarjetas, responsables y fechas; por ello el estado visual original se registra como **No registrado**.

| Columna documentada | Uso dentro del equipo | Evidencia disponible
|---|---|---|
| To Do | Historias priorizadas que aún no comienzan. | Flujo de trabajo descrito en el documento de artefactos Jira. |
| In Progress | Trabajo en desarrollo. | No hay historial exportado de tarjetas. |
| In Review / QA | Revisión de código y pruebas. | Informes de sprint registran pruebas y revisiones, pero no la ubicación diaria de cada tarjeta. |
| Done | Elementos aceptados al cierre del sprint. | Informes S1–S3 registran SP completados e historias. |

**Cuello de botella identificado:** la validación de infraestructura externa (staging, autoescalamiento y failover) condicionó el cierre de elementos técnicos del Sprint 1. En el Sprint 3, la dependencia de OSM podía bloquear CI; se resolvió desacoplando las pruebas mediante una red determinista.

## 5. Mood Chart — estado de ánimo del equipo

Los informes de retrospectiva de Sprints 2 y 3 incluyen una valoración grupal de 4/5. No hay puntuaciones individuales ni registro para Sprints 1 y 4. No se deben completar esas celdas mediante estimación.

| Registro | Sprint 1 | Sprint 2 | Sprint 3 | Sprint 4 |
|---|---:|---:|---:|---:|
| Valoración grupal registrada (1–5) | No registrado | 4/5 | 4/5 | No registrado |
| Comentario respaldado | No hay escala registrada. | El equipo indicó que se cumplieron los objetivos de autenticación y roles. | Incremento aprobado localmente; quedaban validaciones externas. | Retrospectiva describe aprendizajes técnicos y necesidad de distribuir mejor la carga. No hay puntuación numérica. |

**Interpretación:** los registros disponibles reflejan una valoración grupal favorable en S2 y S3. La muestra es limitada y no permite concluir cómo evolucionó el ánimo de cada integrante. Para futuros sprints conviene aplicar una encuesta breve y anónima al cierre.

## 6. Retrospectivas

| Sprint | Qué funcionó | Qué mejorar | Acción o aprendizaje registrado
|---|---|---|
| S1 | Se implementaron módulos iniciales de flota y pedidos. | Separar aceptación técnica local de infraestructura externa. | Mantener pendientes de staging identificados en vez de marcarlos como aprobados. |
| S2 | Autenticación y roles integrados; se reportó cumplimiento de 18/18 SP. | Ampliar pruebas negativas de autorización y conservar evidencia de Jira. | Ejecutar pruebas adicionales de permisos y sesiones. |
| S3 | Mapa, dashboard, PDF e índice espacial; se corrigió dependencia de OSM en pruebas. | Validar staging y usuarios reales. | Mantener datos deterministas y revisión cruzada. |
| S4 | Automatización E2E en tres motores y análisis de rendimiento. | Repartir carga en infraestructura, mejorar trazabilidad de historias y guardar evidencia de usuarios. | Mejorar revisión de código, pruebas reproducibles y documentación operativa. |

## 7. Evidencia adjunta y pendiente

- [Captura del reporte Playwright local](evidencias/reporte-playwright-local.png): muestra el resultado documentado de 27 pruebas E2E.
- [JSON de latencia local](evidencias/api-latency-local-20261123.json): contiene mediciones puntuales de endpoints.
- Los SVG de avance y flujo son reconstrucciones elaboradas para este informe a partir de los SP registrados. No son capturas de Jira.
- **Pendiente del compañero:** exportación/capturas reales de Jira (Backlog, Sprint, Burndown, Burnup, Task Board y cambios de alcance). Cuando se incorporen, se actualizará este documento y su versión.

## 8. Recomendaciones para el próximo equipo

1. Exportar los radiadores en cada cierre de sprint y guardar la fecha de captura.
2. Mantener el tablero actualizado diariamente y registrar impedimentos con responsable y fecha de resolución.
3. No utilizar Story Points como costo ni como porcentaje de avance presupuestal.
4. Registrar estado de ánimo de forma voluntaria y anónima.
5. Relacionar historia, criterio de aceptación, commit, prueba y evidencia visual.


## Control del documento

| Versión | Fecha | Elaboración | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | Consolidación del cierre con evidencia disponible y separación de datos comprobados y pendientes. |
