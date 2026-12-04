[â† Volver al README principal](../../README.md)

# 01. Reporte de Estado del Proyecto

**Proyecto:** EcoLogÃ­stica Huancayo â€” Optimizador de Rutas Sostenibles para DistriRÃ¡pido S.A.C.
**Asignatura:** Taller de Proyectos 2 â€” IngenierÃ­a de Sistemas e InformÃ¡tica
**Fecha de corte:** 04/12/2026  | **VersiÃ³n:** 1.1.0
**Enfoque:** gestiÃ³n hÃ­brida (planificaciÃ³n predictiva y ejecuciÃ³n iterativa).

## Resumen ejecutivo

Al cierre de esta revisiÃ³n, EcoLogÃ­stica cuenta con un producto web integrado para apoyar la operaciÃ³n de entregas de Ãºltima milla en el Valle del Mantaro. La soluciÃ³n reÃºne gestiÃ³n de pedidos, clientes, conductores y vehÃ­culos; generaciÃ³n y visualizaciÃ³n de rutas; seguimiento de entregas; panel de indicadores y reportes. La arquitectura separa una interfaz React/Vite y una API Python/FastAPI, con persistencia SQLAlchemy y soporte de SQLite para desarrollo. El motor de optimizaciÃ³n utiliza OR-Tools y datos de red vial para construir recorridos sujetos a restricciones operativas.

El avance tÃ©cnico estÃ¡ respaldado por informes de sprint, pruebas locales y evidencia del repositorio. AdemÃ¡s, el 04/12/2026 se informÃ³ la ejecuciÃ³n de Docker Compose con los servicios frontend y backend en estado saludable y se probaron los cuatro paneles principales (Administrador, Operador, Conductor y Auditor). Esta Ãºltima comprobaciÃ³n corresponde a la sesiÃ³n de trabajo del equipo; debe conservarse la captura o registro de la prueba junto con el commit entregado. No se presenta como despliegue pÃºblico ni como operaciÃ³n productiva.

**Estado general: AMARILLO.** El producto estÃ¡ implementado y ejecutable localmente; quedan por completar la evidencia de Jira, la conciliaciÃ³n de la lÃ­nea base financiera, el EVM con datos vÃ¡lidos, la grabaciÃ³n del video y la aceptaciÃ³n formal.

## 1. Alcance y entregables

### 1.1 Funcionalidades consolidadas

| Ãrea | Resultado del proyecto | Evidencia / alcance de la afirmaciÃ³n |
|---|---|---|
| Acceso y perfiles | Inicio de sesiÃ³n y autorizaciÃ³n diferenciada por rol. | La documentaciÃ³n tÃ©cnica describe JWT, hash bcrypt y RBAC; el equipo reportÃ³ prueba de acceso a los cuatro paneles el 04/12/2026. |
| GestiÃ³n operativa | Mantenimiento de vehÃ­culos, conductores, clientes y pedidos. | MÃ³dulos presentes en frontend y routers de API. |
| OptimizaciÃ³n | GeneraciÃ³n y reoptimizaciÃ³n de rutas con restricciones de capacidad, ventanas y disponibilidad. | Informes de Sprint 2 y validaciÃ³n del algoritmo. |
| Seguimiento | Mapa, paradas, congestiÃ³n registrada y confirmaciÃ³n de entrega con ubicaciÃ³n. | Resumen de plataforma y pruebas de Sprint 3. |
| Indicadores | Dashboard de operaciÃ³n y sostenibilidad; descarga de PDF. | 12/12 pruebas funcionales documentadas en validaciÃ³n de Sprint 3. |
| Calidad | Pruebas backend, frontend y E2E locales. | Validaciones del repositorio; ver detalle en Reporte de VariaciÃ³n. |
| Empaquetado | Dockerfile, Compose y proxy Nginx para ejecuciÃ³n local. | El equipo reportÃ³ Compose healthy el 04/12/2026; no equivale a hosting pÃºblico. |

### 1.2 Cambios de alcance

Durante la ejecuciÃ³n se incorporaron ajustes de seguridad, optimizaciÃ³n geoespacial, pruebas deterministas y mejoras de interfaz. Se documentaron cambios de alcance en el archivo de seguimiento de cambios. Estos ajustes respondieron a necesidades encontradas al integrar mÃ³dulos y al preparar la validaciÃ³n automatizada. No se encontrÃ³ una aprobaciÃ³n formal de una nueva lÃ­nea base de alcance, costo y cronograma; por ello, se describen como cambios implementados y no como una replanificaciÃ³n aprobada.

### 1.3 Calidad y defectos

En los sprints se registraron defectos corregidos, entre ellos la dependencia de pruebas respecto de OpenStreetMap que podÃ­a bloquear CI. La respuesta fue utilizar una red determinista en las pruebas y fijar tiempos de espera. En el Sprint 3 se documentaron 12 casos de aceptaciÃ³n aprobados. Para Sprint 4 se dispone de evidencia de 27 pruebas E2E locales aprobadas (nueve escenarios por cada uno de tres motores de navegador). Los resultados locales no demuestran por sÃ­ solos una ejecuciÃ³n verde de GitHub Actions ni validaciÃ³n en un entorno de producciÃ³n.

## 2. Cronograma

La planificaciÃ³n inicial considera cuatro iteraciones dentro de catorce semanas. Los informes disponibles registran estos resultados: Sprint 1: 27 SP comprometidos y 14 completados; Sprint 2: 18/18; Sprint 3: 28/28. Para Sprint 4 existe documentaciÃ³n de revisiÃ³n, retrospectiva, Playwright y usabilidad, pero **los puntos comprometidos y completados no estÃ¡n registrados**. La informaciÃ³n de Jira se incorporarÃ¡ cuando el integrante responsable comparta la exportaciÃ³n; hasta entonces se consigna como **No registrado**.

| IteraciÃ³n | Comprometido | Completado | VariaciÃ³n en SP | ObservaciÃ³n |
|---|---:|---:|---:|---|
| Sprint 1 | 27 | 14 | -13 | EN-01 y EN-03 requerÃ­an validaciÃ³n de infraestructura externa. |
| Sprint 2 | 18 | 18 | 0 | Historias de optimizaciÃ³n, pedido exprÃ©s, averÃ­a y seguridad reportadas como completadas. |
| Sprint 3 | 28 | 28 | 0 | Mapa, congestiÃ³n, dashboard, PDF e Ã­ndice espacial. |
| Sprint 4 | No registrado | No registrado | No calculable | Hay evidencia de pruebas y usabilidad; falta exportaciÃ³n del backlog/Jira. |

La fecha exacta de inicio y fin de cada hito de la lÃ­nea base no estÃ¡ consolidada en el acta con un calendario comparable. Por eso no se calcula una desviaciÃ³n en dÃ­as ni se declara impacto cuantificado en la ruta crÃ­tica.

**AcciÃ³n correctiva:** anexar exportaciÃ³n de Jira y calendario aprobado, relacionar cada historia con su aceptaciÃ³n y actualizar la lÃ­nea base mediante control de cambios.

## 3. Costos

El presupuesto detallado de planificaciÃ³n estima **S/ 11 319**, integrado por S/ 10 190 de costo de oportunidad del equipo, S/ 100 de infraestructura y S/ 1 029 de contingencia. Sin embargo, el Acta de ConstituciÃ³n contiene una referencia inicial de S/ 0â€“250. Las dos cifras no tienen una conciliaciÃ³n o aprobaciÃ³n de rebaseline registrada. AdemÃ¡s, no se cuenta con partes de horas reales, comprobantes ni consumo consolidado de servicios.

Por estas razones, S/ 11 319 se conserva como **estimaciÃ³n de planificaciÃ³n**, no como BAC aprobado; el costo real (AC), la variaciÃ³n de costo y el saldo de contingencia quedan sin determinar. No se interpreta â€œsin costo adicional registradoâ€ como gasto cero.

**AcciÃ³n correctiva:** el equipo debe decidir si medirÃ¡ desembolso o costo de oportunidad, aprobar una sola base y registrar horas y gastos por sprint.

## 4. ProyecciÃ³n (Look Ahead)

| Actividad pendiente | Resultado esperado | CondiciÃ³n para cerrarla | Costo pendiente |
|---|---|---|---|
| Incorporar evidencia Jira | Backlog, sprints y radiadores trazables. | ExportaciÃ³n/capturas originales del compaÃ±ero responsable. | No estimado. |
| Completar EVM | PV, EV, AC y EAC calculables. | BAC conciliado y datos por periodo. | No estimado. |
| Cierre audiovisual | MP4 de aproximadamente 5 minutos. | GrabaciÃ³n de pitch y demostraciÃ³n funcional. | No estimado. |
| AceptaciÃ³n | Constancia de revisiÃ³n del producto. | Acta firmada o registro verificable. | No estimado. |
| ValidaciÃ³n externa | Evidencia de entorno remoto, si se exige. | Credenciales y ejecuciÃ³n autorizada. | No estimado. |

## 5. Riesgos, incidentes y comentarios

| Tema | SituaciÃ³n al corte | Respuesta |
|---|---|---|
| Dependencia de OpenStreetMap | Puede afectar pruebas si se depende de red externa. | Pruebas automatizadas con datos de red deterministas; conservar prueba de integraciÃ³n separada. |
| Infraestructura cloud/staging | ConfiguraciÃ³n descrita, pero no se encontrÃ³ evidencia completa de ejecuciÃ³n remota. | No declarar alta disponibilidad ni producciÃ³n sin health checks y logs del entorno. |
| Jira | Capturas/exportaciÃ³n pendientes. | Marcar mÃ©tricas Jira como No registrado hasta recibir el material. |
| EVM | No hay BAC aprobado ni AC real conciliado. | No fabricar Ã­ndices ni proyecciones. |
| Usabilidad | El archivo SUS contiene matriz y cÃ¡lculo, pero advierte que no se adjuntaron formularios/actas que acrediten participantes. | Presentar el resultado como cÃ¡lculo documental pendiente de respaldo de campo. |
| Video y aceptaciÃ³n | No se encontrÃ³ MP4 ni acta de aceptaciÃ³n en el paquete revisado. | Grabar y guardar en `docs/05 Video proyecto`; completar acta cuando ocurra. |

### Comentario final

El principal resultado del equipo es haber integrado una plataforma funcional que permite recorrer el flujo operativo desde el registro de pedidos hasta la planificaciÃ³n y seguimiento de rutas. La principal tarea pendiente ya no es ampliar indiscriminadamente el sistema, sino cerrar la trazabilidad: asociar evidencias, conciliar la gestiÃ³n financiera y documentar la aceptaciÃ³n.


## Control del documento

| VersiÃ³n | Fecha | ElaboraciÃ³n | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | ConsolidaciÃ³n del cierre con evidencia disponible y separaciÃ³n de datos comprobados y pendientes. |
