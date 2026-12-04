[â† Volver al README principal](../../README.md)

# 07. Reporte Final de Lecciones Aprendidas

**Proyecto:** EcoLogÃ­stica Huancayo  | **Fecha de corte:** 04/12/2026  | **VersiÃ³n:** 1.1.0

## 1. PropÃ³sito

Este informe reÃºne los aprendizajes que aparecen en las retrospectivas de los sprints y en la revisiÃ³n tÃ©cnica del proyecto. Se enfoca en decisiones que ayudaron al equipo, dificultades que afectaron el trabajo y recomendaciones que podrÃ­an aplicarse en proyectos similares. No se atribuyen opiniones individuales que no estÃ©n registradas.

## 2. Matriz de aprendizajes

| CategorÃ­a | QuÃ© funcionÃ³ | QuÃ© se debe mejorar | RecomendaciÃ³n para futuros equipos
|---|---|---|---|
| DesempeÃ±o del equipo | Las retrospectivas permitieron revisar resultados y establecer acciones; el equipo logrÃ³ integrar mÃ³dulos de frontend y backend. | En el cierre se concentraron tareas de infraestructura y pruebas; faltÃ³ un registro individual y continuo de carga. | Definir responsables y suplentes, revisar carga semanal y registrar acuerdos con fecha de seguimiento. |
| EvoluciÃ³n y control del alcance | El alcance se organizÃ³ en requisitos, Ã©picas, historias y enablers; los cambios tÃ©cnicos quedaron descritos. | No toda la trazabilidad historiaâ€“commitâ€“pruebaâ€“aceptaciÃ³n estÃ¡ cerrada y faltan datos de Jira. | Mantener una matriz de trazabilidad desde el inicio y exportar el backlog en cada sprint. |
| Cronograma hÃ­brido | Los informes de S1â€“S3 permiten comparar puntos comprometidos y completados. | La lÃ­nea base usa semanas relativas y no permite calcular desviaciÃ³n en dÃ­as; S4 no tiene SP registrados. | Aprobar fechas de calendario, dependencias y ruta crÃ­tica; conservar el historial de replanificaciÃ³n. |
| Presupuesto y costos | El presupuesto separÃ³ horas, herramientas, infraestructura y contingencia. | El acta y el presupuesto detallado tienen referencias distintas; no se registraron horas reales ni gastos. | Diferenciar costo de oportunidad y desembolso, aprobar BAC y registrar AC desde el primer sprint. |
| TÃ©cnicas de estimaciÃ³n | El equipo utilizÃ³ Story Points y pudo comparar S1â€“S3. | La velocidad de S1 fue menor que el compromiso y no hay serie diaria ni estimaciÃ³n de S4. | Estimar con capacidad real, revisar velocidad de varias iteraciones y no completar datos de forma retrospectiva sin fuente. |
| Aseguramiento de calidad | Las pruebas con datos deterministas facilitaron reproducibilidad; se documentaron pruebas backend, frontend, aceptaciÃ³n y E2E. | Las pruebas locales pueden confundirse con CI remoto, staging o producciÃ³n. | Asociar cada resultado a commit, entorno, fecha y comando; mantener suites locales y de integraciÃ³n separadas. |
| Involucramiento de interesados | Se definieron perfiles y tareas para Administrador, Operador, Conductor, Cliente y Auditor. | No se adjuntÃ³ aceptaciÃ³n externa y el cÃ¡lculo SUS no tiene formularios fuente verificables. | Programar sesiones reales, solicitar consentimiento, guardar resultados anonimizados y documentar observaciones. |
| Riesgos, incidentes e impedimentos | El riesgo de dependencia de OSM se abordÃ³ con red determinista en pruebas; se documentaron riesgos de datos, infraestructura y disponibilidad del equipo. | Algunos riesgos dependen de infraestructura o servicios externos que no se validaron en staging. | Asignar propietario y disparador a cada riesgo; probar contingencias y registrar evidencia del cierre. |

## 3. Lecciones tÃ©cnicas especÃ­ficas

### 3.1 IntegraciÃ³n frontendâ€“backend

La integraciÃ³n se vuelve mÃ¡s sencilla cuando el contrato de la API y los formatos de respuesta se acuerdan antes de construir las pantallas. En EcoLogÃ­stica, separar routers por dominio y centralizar las llamadas del frontend ayudÃ³ a mantener organizados los mÃ³dulos. Para futuros proyectos conviene documentar endpoints, cÃ³digos de error y permisos junto con cada historia.

### 3.2 OptimizaciÃ³n de rutas y servicios externos

El motor de rutas depende de datos geogrÃ¡ficos y de restricciones de negocio. La prueba de rendimiento de 150 pedidos y 15 vehÃ­culos terminÃ³ en 18,806 segundos, por debajo del lÃ­mite documentado de 45 segundos. TambiÃ©n se observÃ³ que las pruebas automatizadas no deben depender de que un servicio externo estÃ© disponible; el uso de una red determinista permitiÃ³ reproducir escenarios y evitar bloqueos de CI.

### 3.3 Seguridad y roles

Implementar autorizaciÃ³n por rol desde el diseÃ±o evita que la interfaz sea la Ãºnica barrera de acceso. Los permisos deben verificarse en la API, y las pruebas deben incluir tanto operaciones permitidas como denegadas. Las credenciales y secretos de despliegue deben mantenerse fuera del repositorio.

### 3.4 Sostenibilidad y mediciÃ³n

Los indicadores de emisiones de las rutas son estimaciones construidas con factores configurados; no son mediciones directas de combustible ni emisiones reales. Del mismo modo, un benchmark de CPU demuestra una mejora en la consulta evaluada, no una reducciÃ³n total de la huella ambiental de la organizaciÃ³n. La lecciÃ³n es explicar siempre quÃ© se midiÃ³, con quÃ© datos y cuÃ¡les son los lÃ­mites.

## 4. Acciones recomendadas

| AcciÃ³n | Responsable sugerido | Evidencia de cumplimiento
|---|---|---|
| Conciliar y aprobar una lÃ­nea base Ãºnica de presupuesto. | Responsable de gestiÃ³n y equipo. | Presupuesto versionado y aprobaciÃ³n. |
| Registrar horas y costos por sprint. | Cada integrante / responsable de gestiÃ³n. | Registro de horas y gastos. |
| Exportar Jira y radiadores al cierre de cada iteraciÃ³n. | Responsable del tablero. | ExportaciÃ³n original fechada. |
| Vincular historias con commits y pruebas. | Desarrollo y QA. | Matriz de trazabilidad. |
| Ejecutar validaciones en staging cuando exista entorno. | DevOps / QA. | Logs, URL, commit y health check. |
| Aplicar SUS con participantes reales y consentimiento. | UX / responsable de validaciÃ³n. | Formularios anonimizados y acta. |
| Grabar y validar el video final. | Equipo completo. | MP4 de aproximadamente cinco minutos. |

## 5. Conclusiones de cierre

El desarrollo de EcoLogÃ­stica permitiÃ³ al equipo trabajar con una soluciÃ³n que combina gestiÃ³n operativa, algoritmos de optimizaciÃ³n, mapas, indicadores, seguridad y automatizaciÃ³n de pruebas. Una de las principales lecciones fue que terminar una funcionalidad no significa que toda su aceptaciÃ³n estÃ© cerrada: tambiÃ©n se necesita evidencia reproducible y trazabilidad.

El equipo comprobÃ³ la importancia de separar pruebas locales de validaciones externas, registrar los datos de gestiÃ³n desde el inicio y mantener actualizada la documentaciÃ³n. Para una siguiente versiÃ³n, serÃ­a conveniente priorizar la validaciÃ³n con usuarios reales, la ejecuciÃ³n en un entorno remoto y el seguimiento de mÃ©tricas financieras y de producto.


## Control del documento

| VersiÃ³n | Fecha | ElaboraciÃ³n | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | ConsolidaciÃ³n del cierre con evidencia disponible y separaciÃ³n de datos comprobados y pendientes. |
