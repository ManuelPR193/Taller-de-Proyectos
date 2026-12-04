[â† Volver al README principal](../../README.md)

# 05. Radiadores de InformaciÃ³n

**Proyecto:** EcoLogÃ­stica Huancayo  | **Marco:** Scrum con seguimiento hÃ­brido  | **Corte:** 04/12/2026  | **VersiÃ³n:** 1.1.0

## 1. PropÃ³sito

Los radiadores permiten que el equipo visualice el trabajo y detecte bloqueos sin depender Ãºnicamente de reuniones. En este cierre se separan los datos que aparecen en los informes de sprint de los artefactos originales que deben exportarse desde Jira. El repositorio contiene informaciÃ³n cuantitativa suficiente para reconstruir el avance acumulado de Sprints 1â€“3, pero no contiene capturas verificables de todos los radiadores exigidos.

## 2. Burndown Chart â€” trabajo restante

**Estado de la evidencia:** No registrado como captura original de Jira. Los informes revisados no contienen una serie diaria de trabajo restante ni estimaciones por dÃ­a.

El Burndown oficial debe mostrar, para cada dÃ­a del sprint, el trabajo pendiente y la lÃ­nea ideal. Con los datos actuales no se puede reconstruir esa curva sin inventar puntos diarios. Como referencia de cierre, S1 iniciÃ³ con 27 SP comprometidos y reportÃ³ 14 SP completados; S2 registrÃ³ 18/18 y S3 28/28. Estos totales no permiten conocer el ritmo diario ni la fecha en que cada historia pasÃ³ a Done.

**AnÃ¡lisis:** el Sprint 1 terminÃ³ con 13 SP menos de los comprometidos; en S2 y S3 se alcanzÃ³ el total comprometido reportado. Para el siguiente proyecto, actualizar el tablero a diario y exportar el grÃ¡fico al cerrar cada iteraciÃ³n.

## 3. Burnup Chart â€” trabajo completado y cambios de alcance

![Flujo acumulado de SP reconstruido](evidencias/flujo_acumulado_sp.svg)

**Nota:** grÃ¡fico reconstruido desde informes de sprint, no exportaciÃ³n Jira. Acumulado conocido: 73 SP comprometidos y 60 SP completados al finalizar S3. No se incluyen Sprint 4 ni cambios diarios de alcance, porque no estÃ¡n registrados.

**AnÃ¡lisis:** el grÃ¡fico permite ver la diferencia acumulada de 13 SP, originada en S1. Para convertirlo en Burnup completo se requiere la evoluciÃ³n del alcance total por fecha y el historial de historias aÃ±adidas/eliminadas.

## 4. Task Board / Kanban

**Estado de la evidencia:** la documentaciÃ³n de planificaciÃ³n describe las columnas To Do, In Progress, In Review/QA y Done. No se adjunta una captura del tablero Jira con tarjetas, responsables y fechas; por ello el estado visual original se registra como **No registrado**.

| Columna documentada | Uso dentro del equipo | Evidencia disponible
|---|---|---|
| To Do | Historias priorizadas que aÃºn no comienzan. | Flujo de trabajo descrito en el documento de artefactos Jira. |
| In Progress | Trabajo en desarrollo. | No hay historial exportado de tarjetas. |
| In Review / QA | RevisiÃ³n de cÃ³digo y pruebas. | Informes de sprint registran pruebas y revisiones, pero no la ubicaciÃ³n diaria de cada tarjeta. |
| Done | Elementos aceptados al cierre del sprint. | Informes S1â€“S3 registran SP completados e historias. |

**Cuello de botella identificado:** la validaciÃ³n de infraestructura externa (staging, autoescalamiento y failover) condicionÃ³ el cierre de elementos tÃ©cnicos del Sprint 1. En el Sprint 3, la dependencia de OSM podÃ­a bloquear CI; se resolviÃ³ desacoplando las pruebas mediante una red determinista.

## 5. Mood Chart â€” estado de Ã¡nimo del equipo

Los informes de retrospectiva de Sprints 2 y 3 incluyen una valoraciÃ³n grupal de 4/5. No hay puntuaciones individuales ni registro para Sprints 1 y 4. No se deben completar esas celdas mediante estimaciÃ³n.

| Registro | Sprint 1 | Sprint 2 | Sprint 3 | Sprint 4 |
|---|---:|---:|---:|---:|
| ValoraciÃ³n grupal registrada (1â€“5) | No registrado | 4/5 | 4/5 | No registrado |
| Comentario respaldado | No hay escala registrada. | El equipo indicÃ³ que se cumplieron los objetivos de autenticaciÃ³n y roles. | Incremento aprobado localmente; quedaban validaciones externas. | Retrospectiva describe aprendizajes tÃ©cnicos y necesidad de distribuir mejor la carga. No hay puntuaciÃ³n numÃ©rica. |

**InterpretaciÃ³n:** los registros disponibles reflejan una valoraciÃ³n grupal favorable en S2 y S3. La muestra es limitada y no permite concluir cÃ³mo evolucionÃ³ el Ã¡nimo de cada integrante. Para futuros sprints conviene aplicar una encuesta breve y anÃ³nima al cierre.

## 6. Retrospectivas

| Sprint | QuÃ© funcionÃ³ | QuÃ© mejorar | AcciÃ³n o aprendizaje registrado
|---|---|---|
| S1 | Se implementaron mÃ³dulos iniciales de flota y pedidos. | Separar aceptaciÃ³n tÃ©cnica local de infraestructura externa. | Mantener pendientes de staging identificados en vez de marcarlos como aprobados. |
| S2 | AutenticaciÃ³n y roles integrados; se reportÃ³ cumplimiento de 18/18 SP. | Ampliar pruebas negativas de autorizaciÃ³n y conservar evidencia de Jira. | Ejecutar pruebas adicionales de permisos y sesiones. |
| S3 | Mapa, dashboard, PDF e Ã­ndice espacial; se corrigiÃ³ dependencia de OSM en pruebas. | Validar staging y usuarios reales. | Mantener datos deterministas y revisiÃ³n cruzada. |
| S4 | AutomatizaciÃ³n E2E en tres motores y anÃ¡lisis de rendimiento. | Repartir carga en infraestructura, mejorar trazabilidad de historias y guardar evidencia de usuarios. | Mejorar revisiÃ³n de cÃ³digo, pruebas reproducibles y documentaciÃ³n operativa. |

## 7. Evidencia adjunta y pendiente

- [Captura del reporte Playwright local](evidencias/reporte-playwright-local.png): muestra el resultado documentado de 27 pruebas E2E.
- [JSON de latencia local](evidencias/api-latency-local-20261123.json): contiene mediciones puntuales de endpoints.
- Los SVG de avance y flujo son reconstrucciones elaboradas para este informe a partir de los SP registrados. No son capturas de Jira.
- **Pendiente del compaÃ±ero:** exportaciÃ³n/capturas reales de Jira (Backlog, Sprint, Burndown, Burnup, Task Board y cambios de alcance). Cuando se incorporen, se actualizarÃ¡ este documento y su versiÃ³n.

## 8. Recomendaciones para el prÃ³ximo equipo

1. Exportar los radiadores en cada cierre de sprint y guardar la fecha de captura.
2. Mantener el tablero actualizado diariamente y registrar impedimentos con responsable y fecha de resoluciÃ³n.
3. No utilizar Story Points como costo ni como porcentaje de avance presupuestal.
4. Registrar estado de Ã¡nimo de forma voluntaria y anÃ³nima.
5. Relacionar historia, criterio de aceptaciÃ³n, commit, prueba y evidencia visual.


## Control del documento

| VersiÃ³n | Fecha | ElaboraciÃ³n | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | ConsolidaciÃ³n del cierre con evidencia disponible y separaciÃ³n de datos comprobados y pendientes. |
