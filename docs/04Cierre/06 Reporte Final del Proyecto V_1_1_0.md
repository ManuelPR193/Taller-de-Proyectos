[â† Volver al README principal](../../README.md)

# 06. Reporte Final del Proyecto

**Proyecto:** EcoLogÃ­stica Huancayo â€” Optimizador de Rutas Sostenibles para DistriRÃ¡pido S.A.C.
**Fecha de corte:** 04/12/2026  | **VersiÃ³n:** 1.1.0
**Equipo:** Manuel Yeferson Parraga Recuay, Sheila Suarez Suarez, David AndrÃ© Guevara Moscoso y Jair Felix Romero.

## 1. DescripciÃ³n general

EcoLogÃ­stica Huancayo es una plataforma web planteada para apoyar la distribuciÃ³n de Ãºltima milla de DistriRÃ¡pido S.A.C. en Huancayo y zonas del Valle del Mantaro. El problema abordado es la gestiÃ³n separada de pedidos, recursos de transporte y recorridos, que dificulta organizar entregas, conocer el estado de cada pedido y revisar el impacto estimado de las rutas.

La soluciÃ³n integra mÃ³dulos para administrar vehÃ­culos, conductores, clientes y pedidos; generar rutas considerando restricciones operativas; visualizar recorridos en un mapa; registrar entregas desde el perfil del conductor; consultar indicadores de sostenibilidad y descargar reportes. El sistema distingue perfiles de Administrador, Operador, Conductor, Cliente y Auditor, con permisos diferenciados.

La interfaz se desarrollÃ³ con React y Vite. La API utiliza Python y FastAPI, con SQLAlchemy para persistencia. El cÃ¡lculo de rutas se apoya en OR-Tools y datos de red vial. Para desarrollo se utilizÃ³ SQLite y se documentÃ³ configuraciÃ³n para PostgreSQL. Docker Compose permite ejecutar los servicios en un entorno local.

## 2. Resumen de desempeÃ±o

### 2.1 Alcance: predictivo y adaptativo

El alcance predictivo definiÃ³ los mÃ³dulos, requisitos funcionales/no funcionales, arquitectura y restricciones de negocio. La ejecuciÃ³n adaptativa distribuyÃ³ el desarrollo en cuatro sprints. Entre los resultados principales estÃ¡n:

- GestiÃ³n de flota, conductores, clientes y pedidos.
- AutenticaciÃ³n y control de acceso por roles.
- GeneraciÃ³n y reoptimizaciÃ³n de rutas ante pedidos urgentes y cambios de disponibilidad.
- Mapa con paradas y estado de congestiÃ³n registrado.
- Modo conductor y confirmaciÃ³n de entrega con ubicaciÃ³n.
- Dashboard de indicadores operativos y ambientales estimados.
- Reportes PDF y pruebas automatizadas.
- Empaquetado para ejecuciÃ³n local con Docker Compose.

No se presenta como cumplido el despliegue de alta disponibilidad en Kubernetes ni el failover en un clÃºster real, porque la documentaciÃ³n los condiciona a infraestructura externa.

### 2.2 Calidad

| VerificaciÃ³n | Resultado reportado | Alcance de la conclusiÃ³n
|---|---|---|
| Backend | 54 pruebas aprobadas; cobertura entre 89 % y 90 % segÃºn validaciÃ³n. | Ejecuciones locales documentadas, no una Ãºnica mediciÃ³n combinada. |
| Frontend | 3 pruebas aprobadas y build Vite correcto. | ValidaciÃ³n local. |
| AceptaciÃ³n Sprint 3 | 12/12 casos aprobados. | Casos documentados de mapa, trÃ¡fico, dashboard, PDF, rendimiento, 3G, accesibilidad e Ã­ndice espacial. |
| E2E Sprint 4 | 27/27 casos aprobados: 9 por motor Chromium, Firefox y WebKit. | EjecuciÃ³n local del 20/11/2026. |
| Seguridad | JWT, RBAC, bcrypt y cifrado AES-256-GCM de DNI descritos en la documentaciÃ³n tÃ©cnica. | ImplementaciÃ³n documentada; no equivale a auditorÃ­a independiente de seguridad. |
| Accesibilidad | Cero violaciones A/AA reportadas en el escenario probado con axe-core. | No cubre auditorÃ­a manual completa de todas las pantallas. |

### 2.3 Cronograma

| Hito | Enfoque | Fecha documentada | Resultado |
|---|---|---|---|
| PlanificaciÃ³n inicial | Predictivo | 28/08/2026 | Acta, visiÃ³n, requisitos, arquitectura y presupuesto. |
| Sprint 1 | Adaptativo | 25/09/2026 | 14 de 27 SP completados. |
| Sprint 2 | Adaptativo | 09/10/2026 | 18 de 18 SP completados. |
| Sprint 3 | Adaptativo | 30/10/2026 | 28 de 28 SP completados. |
| Sprint 4 | Adaptativo | Evidencia tÃ©cnica 20/11/2026 | Pruebas E2E, revisiÃ³n, retrospectiva y usabilidad; SP no registrados. |
| Empaquetado local Docker | TÃ©cnico | 04/12/2026 | Equipo reportÃ³ servicios healthy y acceso a cuatro paneles. |

No se calcula desviaciÃ³n total en dÃ­as: falta una lÃ­nea base de fechas planificadas por hito y el registro de compromiso de Sprint 4.

### 2.4 Costos

El presupuesto detallado presenta S/ 11 319 como estimaciÃ³n acadÃ©mica, que incluye costo de oportunidad de horas, infraestructura y contingencia. El Acta de ConstituciÃ³n presenta otra referencia (S/ 0â€“250). No hay aprobaciÃ³n de una reestimaciÃ³n que concilie ambas cifras ni registro de horas y gastos reales. Por eso el costo final real y la variaciÃ³n quedan **no determinados**. El presupuesto empresarial simulado de inversiÃ³n no se mezcla con el costo del trabajo acadÃ©mico del equipo.

## 3. Riesgos, incidentes e impedimentos

| ID / asunto | Tipo | Impacto al cierre | Respuesta / situaciÃ³n
|---|---|---|---|
| RSK-02 â€” curva de aprendizaje de optimizaciÃ³n | Riesgo | ElevÃ³ la complejidad tÃ©cnica del motor de rutas. | Se documenta implementaciÃ³n con OR-Tools y validaciÃ³n de escenarios. |
| RSK-03 / RSK-04 â€” datos externos y cobertura vial | Riesgo | La calidad de la ruta depende de la disponibilidad/cobertura de datos. | Se mantiene manejo de ausencia de trÃ¡fico y red determinista para pruebas. |
| RSK-05 â€” disponibilidad del equipo | Riesgo | Puede concentrar tareas de infraestructura y pruebas en fechas de cierre. | La retrospectiva S4 recomienda equilibrar la carga y reforzar sincronizaciÃ³n. |
| IMP-01 â€” dependencia de OSM en CI | Impedimento | PodÃ­a bloquear pruebas automatizadas. | Resuelto usando red determinista y timeout. |
| Staging / PostgreSQL / failover | Impedimento externo | No se acredita ejecuciÃ³n completa en clÃºster remoto. | Requiere secretos, permisos y entorno de pruebas. |
| Jira y radiadores | Pendiente documental | No se dispone de exportaciÃ³n original para Sprint 4 y grÃ¡ficos diarios. | Se consignarÃ¡ â€œNo registradoâ€ hasta recibir evidencia del compaÃ±ero. |

## 4. EvaluaciÃ³n del Ã©xito y cierre

### 4.1 Resultado tÃ©cnico

El proyecto alcanza un resultado tÃ©cnico favorable en el entorno local: los mÃ³dulos principales estÃ¡n integrados, las pruebas documentadas muestran resultados positivos y el equipo informÃ³ la ejecuciÃ³n de Docker Compose con los cuatro paneles probados. La demostraciÃ³n debe realizarse sobre el mismo paquete y commit que se entregue.

### 4.2 SatisfacciÃ³n de interesados

No se adjuntÃ³ acta de aceptaciÃ³n del negocio ni del docente. El documento SUS presenta un cÃ¡lculo de 87 puntos basado en una matriz de diez registros, pero tambiÃ©n indica que no se conservaron formularios, actas ni consentimiento que permitan verificar la aplicaciÃ³n real. En consecuencia, no se declara satisfacciÃ³n de usuarios como resultado comprobado.

### 4.3 SatisfacciÃ³n del equipo

Las retrospectivas de Sprints 2 y 3 registran una valoraciÃ³n grupal de 4/5. Sprint 4 contiene reflexiones cualitativas, pero no una puntuaciÃ³n numÃ©rica. La valoraciÃ³n se reporta como dato parcial y no como encuesta individual.

### 4.4 TransiciÃ³n operativa y cierre administrativo

La documentaciÃ³n tÃ©cnica de instalaciÃ³n y Docker facilita reproducir el entorno local. Para considerar completa la transiciÃ³n se requiere entregar instrucciones, verificar persistencia, definir responsable de mantenimiento y resguardar credenciales fuera del repositorio. El cierre administrativo requiere adjuntar el video MP4, la evidencia Jira pendiente y el acta de aceptaciÃ³n una vez realizada la presentaciÃ³n.

**Dictamen:** cierre tÃ©cnico local favorable; cierre acadÃ©mico y aceptaciÃ³n formal pendientes de completar con las evidencias indicadas.


## Control del documento

| VersiÃ³n | Fecha | ElaboraciÃ³n | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | ConsolidaciÃ³n del cierre con evidencia disponible y separaciÃ³n de datos comprobados y pendientes. |
