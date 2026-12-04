[← Volver al README principal](../../README.md)

# 07. Reporte Final de Lecciones Aprendidas

**Proyecto:** EcoLogística Huancayo  | **Fecha de corte:** 04/12/2026  | **Versión:** 1.1.0

## 1. Propósito

Este informe reúne los aprendizajes que aparecen en las retrospectivas de los sprints y en la revisión técnica del proyecto. Se enfoca en decisiones que ayudaron al equipo, dificultades que afectaron el trabajo y recomendaciones que podrían aplicarse en proyectos similares. No se atribuyen opiniones individuales que no estén registradas.

## 2. Matriz de aprendizajes

| Categoría | Qué funcionó | Qué se debe mejorar | Recomendación para futuros equipos
|---|---|---|---|
| Desempeño del equipo | Las retrospectivas permitieron revisar resultados y establecer acciones; el equipo logró integrar módulos de frontend y backend. | En el cierre se concentraron tareas de infraestructura y pruebas; faltó un registro individual y continuo de carga. | Definir responsables y suplentes, revisar carga semanal y registrar acuerdos con fecha de seguimiento. |
| Evolución y control del alcance | El alcance se organizó en requisitos, épicas, historias y enablers; los cambios técnicos quedaron descritos. | No toda la trazabilidad historia–commit–prueba–aceptación está cerrada y faltan datos de Jira. | Mantener una matriz de trazabilidad desde el inicio y exportar el backlog en cada sprint. |
| Cronograma híbrido | Los informes de S1–S3 permiten comparar puntos comprometidos y completados. | La línea base usa semanas relativas y no permite calcular desviación en días; S4 no tiene SP registrados. | Aprobar fechas de calendario, dependencias y ruta crítica; conservar el historial de replanificación. |
| Presupuesto y costos | El presupuesto separó horas, herramientas, infraestructura y contingencia. | El acta y el presupuesto detallado tienen referencias distintas; no se registraron horas reales ni gastos. | Diferenciar costo de oportunidad y desembolso, aprobar BAC y registrar AC desde el primer sprint. |
| Técnicas de estimación | El equipo utilizó Story Points y pudo comparar S1–S3. | La velocidad de S1 fue menor que el compromiso y no hay serie diaria ni estimación de S4. | Estimar con capacidad real, revisar velocidad de varias iteraciones y no completar datos de forma retrospectiva sin fuente. |
| Aseguramiento de calidad | Las pruebas con datos deterministas facilitaron reproducibilidad; se documentaron pruebas backend, frontend, aceptación y E2E. | Las pruebas locales pueden confundirse con CI remoto, staging o producción. | Asociar cada resultado a commit, entorno, fecha y comando; mantener suites locales y de integración separadas. |
| Involucramiento de interesados | Se definieron perfiles y tareas para Administrador, Operador, Conductor, Cliente y Auditor. | No se adjuntó aceptación externa y el cálculo SUS no tiene formularios fuente verificables. | Programar sesiones reales, solicitar consentimiento, guardar resultados anonimizados y documentar observaciones. |
| Riesgos, incidentes e impedimentos | El riesgo de dependencia de OSM se abordó con red determinista en pruebas; se documentaron riesgos de datos, infraestructura y disponibilidad del equipo. | Algunos riesgos dependen de infraestructura o servicios externos que no se validaron en staging. | Asignar propietario y disparador a cada riesgo; probar contingencias y registrar evidencia del cierre. |

## 3. Lecciones técnicas específicas

### 3.1 Integración frontend–backend

La integración se vuelve más sencilla cuando el contrato de la API y los formatos de respuesta se acuerdan antes de construir las pantallas. En EcoLogística, separar routers por dominio y centralizar las llamadas del frontend ayudó a mantener organizados los módulos. Para futuros proyectos conviene documentar endpoints, códigos de error y permisos junto con cada historia.

### 3.2 Optimización de rutas y servicios externos

El motor de rutas depende de datos geográficos y de restricciones de negocio. La prueba de rendimiento de 150 pedidos y 15 vehículos terminó en 18,806 segundos, por debajo del límite documentado de 45 segundos. También se observó que las pruebas automatizadas no deben depender de que un servicio externo esté disponible; el uso de una red determinista permitió reproducir escenarios y evitar bloqueos de CI.

### 3.3 Seguridad y roles

Implementar autorización por rol desde el diseño evita que la interfaz sea la única barrera de acceso. Los permisos deben verificarse en la API, y las pruebas deben incluir tanto operaciones permitidas como denegadas. Las credenciales y secretos de despliegue deben mantenerse fuera del repositorio.

### 3.4 Sostenibilidad y medición

Los indicadores de emisiones de las rutas son estimaciones construidas con factores configurados; no son mediciones directas de combustible ni emisiones reales. Del mismo modo, un benchmark de CPU demuestra una mejora en la consulta evaluada, no una reducción total de la huella ambiental de la organización. La lección es explicar siempre qué se midió, con qué datos y cuáles son los límites.

## 4. Acciones recomendadas

| Acción | Responsable sugerido | Evidencia de cumplimiento
|---|---|---|
| Conciliar y aprobar una línea base única de presupuesto. | Responsable de gestión y equipo. | Presupuesto versionado y aprobación. |
| Registrar horas y costos por sprint. | Cada integrante / responsable de gestión. | Registro de horas y gastos. |
| Exportar Jira y radiadores al cierre de cada iteración. | Responsable del tablero. | Exportación original fechada. |
| Vincular historias con commits y pruebas. | Desarrollo y QA. | Matriz de trazabilidad. |
| Ejecutar validaciones en staging cuando exista entorno. | DevOps / QA. | Logs, URL, commit y health check. |
| Aplicar SUS con participantes reales y consentimiento. | UX / responsable de validación. | Formularios anonimizados y acta. |
| Grabar y validar el video final. | Equipo completo. | MP4 de aproximadamente cinco minutos. |

## 5. Conclusiones de cierre

El desarrollo de EcoLogística permitió al equipo trabajar con una solución que combina gestión operativa, algoritmos de optimización, mapas, indicadores, seguridad y automatización de pruebas. Una de las principales lecciones fue que terminar una funcionalidad no significa que toda su aceptación esté cerrada: también se necesita evidencia reproducible y trazabilidad.

El equipo comprobó la importancia de separar pruebas locales de validaciones externas, registrar los datos de gestión desde el inicio y mantener actualizada la documentación. Para una siguiente versión, sería conveniente priorizar la validación con usuarios reales, la ejecución en un entorno remoto y el seguimiento de métricas financieras y de producto.


## Control del documento

| Versión | Fecha | Elaboración | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | Consolidación del cierre con evidencia disponible y separación de datos comprobados y pendientes. |
