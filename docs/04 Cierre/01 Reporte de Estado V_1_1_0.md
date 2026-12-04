[← Volver al README principal](../../README.md)

# 01. Reporte de Estado del Proyecto

**Proyecto:** EcoLogística Huancayo — Optimizador de Rutas Sostenibles para DistriRápido S.A.C.
**Asignatura:** Taller de Proyectos 2 — Ingeniería de Sistemas e Informática
**Fecha de corte:** 04/12/2026  | **Versión:** 1.1.0
**Enfoque:** gestión híbrida (planificación predictiva y ejecución iterativa).

## Resumen ejecutivo

Al cierre de esta revisión, EcoLogística cuenta con un producto web integrado para apoyar la operación de entregas de última milla en el Valle del Mantaro. La solución reúne gestión de pedidos, clientes, conductores y vehículos; generación y visualización de rutas; seguimiento de entregas; panel de indicadores y reportes. La arquitectura separa una interfaz React/Vite y una API Python/FastAPI, con persistencia SQLAlchemy y soporte de SQLite para desarrollo. El motor de optimización utiliza OR-Tools y datos de red vial para construir recorridos sujetos a restricciones operativas.

El avance técnico está respaldado por informes de sprint, pruebas locales y evidencia del repositorio. Además, el 04/12/2026 se informó la ejecución de Docker Compose con los servicios frontend y backend en estado saludable y se probaron los cuatro paneles principales (Administrador, Operador, Conductor y Auditor). Esta última comprobación corresponde a la sesión de trabajo del equipo; debe conservarse la captura o registro de la prueba junto con el commit entregado. No se presenta como despliegue público ni como operación productiva.

**Estado general: AMARILLO.** El producto está implementado y ejecutable localmente; quedan por completar la evidencia de Jira, la conciliación de la línea base financiera, el EVM con datos válidos, la grabación del video y la aceptación formal.

## 1. Alcance y entregables

### 1.1 Funcionalidades consolidadas

| Área | Resultado del proyecto | Evidencia / alcance de la afirmación |
|---|---|---|
| Acceso y perfiles | Inicio de sesión y autorización diferenciada por rol. | La documentación técnica describe JWT, hash bcrypt y RBAC; el equipo reportó prueba de acceso a los cuatro paneles el 04/12/2026. |
| Gestión operativa | Mantenimiento de vehículos, conductores, clientes y pedidos. | Módulos presentes en frontend y routers de API. |
| Optimización | Generación y reoptimización de rutas con restricciones de capacidad, ventanas y disponibilidad. | Informes de Sprint 2 y validación del algoritmo. |
| Seguimiento | Mapa, paradas, congestión registrada y confirmación de entrega con ubicación. | Resumen de plataforma y pruebas de Sprint 3. |
| Indicadores | Dashboard de operación y sostenibilidad; descarga de PDF. | 12/12 pruebas funcionales documentadas en validación de Sprint 3. |
| Calidad | Pruebas backend, frontend y E2E locales. | Validaciones del repositorio; ver detalle en Reporte de Variación. |
| Empaquetado | Dockerfile, Compose y proxy Nginx para ejecución local. | El equipo reportó Compose healthy el 04/12/2026; no equivale a hosting público. |

### 1.2 Cambios de alcance

Durante la ejecución se incorporaron ajustes de seguridad, optimización geoespacial, pruebas deterministas y mejoras de interfaz. Se documentaron cambios de alcance en el archivo de seguimiento de cambios. Estos ajustes respondieron a necesidades encontradas al integrar módulos y al preparar la validación automatizada. No se encontró una aprobación formal de una nueva línea base de alcance, costo y cronograma; por ello, se describen como cambios implementados y no como una replanificación aprobada.

### 1.3 Calidad y defectos

En los sprints se registraron defectos corregidos, entre ellos la dependencia de pruebas respecto de OpenStreetMap que podía bloquear CI. La respuesta fue utilizar una red determinista en las pruebas y fijar tiempos de espera. En el Sprint 3 se documentaron 12 casos de aceptación aprobados. Para Sprint 4 se dispone de evidencia de 27 pruebas E2E locales aprobadas (nueve escenarios por cada uno de tres motores de navegador). Los resultados locales no demuestran por sí solos una ejecución verde de GitHub Actions ni validación en un entorno de producción.

## 2. Cronograma

La planificación inicial considera cuatro iteraciones dentro de catorce semanas. Los informes disponibles registran estos resultados: Sprint 1: 27 SP comprometidos y 14 completados; Sprint 2: 18/18; Sprint 3: 28/28. Para Sprint 4 existe documentación de revisión, retrospectiva, Playwright y usabilidad, pero **los puntos comprometidos y completados no están registrados**. La información de Jira se incorporará cuando el integrante responsable comparta la exportación; hasta entonces se consigna como **No registrado**.

| Iteración | Comprometido | Completado | Variación en SP | Observación |
|---|---:|---:|---:|---|
| Sprint 1 | 27 | 14 | -13 | EN-01 y EN-03 requerían validación de infraestructura externa. |
| Sprint 2 | 18 | 18 | 0 | Historias de optimización, pedido exprés, avería y seguridad reportadas como completadas. |
| Sprint 3 | 28 | 28 | 0 | Mapa, congestión, dashboard, PDF e índice espacial. |
| Sprint 4 | No registrado | No registrado | No calculable | Hay evidencia de pruebas y usabilidad; falta exportación del backlog/Jira. |

La fecha exacta de inicio y fin de cada hito de la línea base no está consolidada en el acta con un calendario comparable. Por eso no se calcula una desviación en días ni se declara impacto cuantificado en la ruta crítica.

**Acción correctiva:** anexar exportación de Jira y calendario aprobado, relacionar cada historia con su aceptación y actualizar la línea base mediante control de cambios.

## 3. Costos

El presupuesto detallado de planificación estima **S/ 11 319**, integrado por S/ 10 190 de costo de oportunidad del equipo, S/ 100 de infraestructura y S/ 1 029 de contingencia. Sin embargo, el Acta de Constitución contiene una referencia inicial de S/ 0–250. Las dos cifras no tienen una conciliación o aprobación de rebaseline registrada. Además, no se cuenta con partes de horas reales, comprobantes ni consumo consolidado de servicios.

Por estas razones, S/ 11 319 se conserva como **estimación de planificación**, no como BAC aprobado; el costo real (AC), la variación de costo y el saldo de contingencia quedan sin determinar. No se interpreta “sin costo adicional registrado” como gasto cero.

**Acción correctiva:** el equipo debe decidir si medirá desembolso o costo de oportunidad, aprobar una sola base y registrar horas y gastos por sprint.

## 4. Proyección (Look Ahead)

| Actividad pendiente | Resultado esperado | Condición para cerrarla | Costo pendiente |
|---|---|---|---|
| Incorporar evidencia Jira | Backlog, sprints y radiadores trazables. | Exportación/capturas originales del compañero responsable. | No estimado. |
| Completar EVM | PV, EV, AC y EAC calculables. | BAC conciliado y datos por periodo. | No estimado. |
| Cierre audiovisual | MP4 de aproximadamente 5 minutos. | Grabación de pitch y demostración funcional. | No estimado. |
| Aceptación | Constancia de revisión del producto. | Acta firmada o registro verificable. | No estimado. |
| Validación externa | Evidencia de entorno remoto, si se exige. | Credenciales y ejecución autorizada. | No estimado. |

## 5. Riesgos, incidentes y comentarios

| Tema | Situación al corte | Respuesta |
|---|---|---|
| Dependencia de OpenStreetMap | Puede afectar pruebas si se depende de red externa. | Pruebas automatizadas con datos de red deterministas; conservar prueba de integración separada. |
| Infraestructura cloud/staging | Configuración descrita, pero no se encontró evidencia completa de ejecución remota. | No declarar alta disponibilidad ni producción sin health checks y logs del entorno. |
| Jira | Capturas/exportación pendientes. | Marcar métricas Jira como No registrado hasta recibir el material. |
| EVM | No hay BAC aprobado ni AC real conciliado. | No fabricar índices ni proyecciones. |
| Usabilidad | El archivo SUS contiene matriz y cálculo, pero advierte que no se adjuntaron formularios/actas que acrediten participantes. | Presentar el resultado como cálculo documental pendiente de respaldo de campo. |
| Video y aceptación | No se encontró MP4 ni acta de aceptación en el paquete revisado. | Grabar y guardar en `docs/05 Video proyecto`; completar acta cuando ocurra. |

### Comentario final

El principal resultado del equipo es haber integrado una plataforma funcional que permite recorrer el flujo operativo desde el registro de pedidos hasta la planificación y seguimiento de rutas. La principal tarea pendiente ya no es ampliar indiscriminadamente el sistema, sino cerrar la trazabilidad: asociar evidencias, conciliar la gestión financiera y documentar la aceptación.


## Control del documento

| Versión | Fecha | Elaboración | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | Consolidación del cierre con evidencia disponible y separación de datos comprobados y pendientes. |
