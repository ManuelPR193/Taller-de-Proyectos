[← Volver al README principal](../../README.md)

# 06. Reporte Final del Proyecto

**Proyecto:** EcoLogística Huancayo — Optimizador de Rutas Sostenibles para DistriRápido S.A.C.
**Fecha de corte:** 04/12/2026  | **Versión:** 1.1.0
**Equipo:** Manuel Yeferson Parraga Recuay, Sheila Suarez Suarez, David André Guevara Moscoso y Jair Felix Romero.

## 1. Descripción general

EcoLogística Huancayo es una plataforma web planteada para apoyar la distribución de última milla de DistriRápido S.A.C. en Huancayo y zonas del Valle del Mantaro. El problema abordado es la gestión separada de pedidos, recursos de transporte y recorridos, que dificulta organizar entregas, conocer el estado de cada pedido y revisar el impacto estimado de las rutas.

La solución integra módulos para administrar vehículos, conductores, clientes y pedidos; generar rutas considerando restricciones operativas; visualizar recorridos en un mapa; registrar entregas desde el perfil del conductor; consultar indicadores de sostenibilidad y descargar reportes. El sistema distingue perfiles de Administrador, Operador, Conductor, Cliente y Auditor, con permisos diferenciados.

La interfaz se desarrolló con React y Vite. La API utiliza Python y FastAPI, con SQLAlchemy para persistencia. El cálculo de rutas se apoya en OR-Tools y datos de red vial. Para desarrollo se utilizó SQLite y se documentó configuración para PostgreSQL. Docker Compose permite ejecutar los servicios en un entorno local.

## 2. Resumen de desempeño

### 2.1 Alcance: predictivo y adaptativo

El alcance predictivo definió los módulos, requisitos funcionales/no funcionales, arquitectura y restricciones de negocio. La ejecución adaptativa distribuyó el desarrollo en cuatro sprints. Entre los resultados principales están:

- Gestión de flota, conductores, clientes y pedidos.
- Autenticación y control de acceso por roles.
- Generación y reoptimización de rutas ante pedidos urgentes y cambios de disponibilidad.
- Mapa con paradas y estado de congestión registrado.
- Modo conductor y confirmación de entrega con ubicación.
- Dashboard de indicadores operativos y ambientales estimados.
- Reportes PDF y pruebas automatizadas.
- Empaquetado para ejecución local con Docker Compose.

No se presenta como cumplido el despliegue de alta disponibilidad en Kubernetes ni el failover en un clúster real, porque la documentación los condiciona a infraestructura externa.

### 2.2 Calidad

| Verificación | Resultado reportado | Alcance de la conclusión
|---|---|---|
| Backend | 54 pruebas aprobadas; cobertura entre 89 % y 90 % según validación. | Ejecuciones locales documentadas, no una única medición combinada. |
| Frontend | 3 pruebas aprobadas y build Vite correcto. | Validación local. |
| Aceptación Sprint 3 | 12/12 casos aprobados. | Casos documentados de mapa, tráfico, dashboard, PDF, rendimiento, 3G, accesibilidad e índice espacial. |
| E2E Sprint 4 | 27/27 casos aprobados: 9 por motor Chromium, Firefox y WebKit. | Ejecución local del 20/11/2026. |
| Seguridad | JWT, RBAC, bcrypt y cifrado AES-256-GCM de DNI descritos en la documentación técnica. | Implementación documentada; no equivale a auditoría independiente de seguridad. |
| Accesibilidad | Cero violaciones A/AA reportadas en el escenario probado con axe-core. | No cubre auditoría manual completa de todas las pantallas. |

La verificación local del 04/12/2026 sobre la rama `feature/ecologistica-final` (código `dc3d097`) registró 64 pruebas aprobadas y una omitida en el backend, 14 aprobadas en el frontend y compilación de producción correcta. Los resultados E2E de la tabla corresponden al Sprint 4.

### 2.3 Cronograma

| Hito | Enfoque | Fecha documentada | Resultado |
|---|---|---|---|
| Planificación inicial | Predictivo | 28/08/2026 | Acta, visión, requisitos, arquitectura y presupuesto. |
| Sprint 1 | Adaptativo | 25/09/2026 | 14 de 27 SP completados. |
| Sprint 2 | Adaptativo | 09/10/2026 | 18 de 18 SP completados. |
| Sprint 3 | Adaptativo | 30/10/2026 | 28 de 28 SP completados. |
| Sprint 4 | Adaptativo | Evidencia técnica 20/11/2026 | Pruebas E2E, revisión, retrospectiva y usabilidad; SP no registrados. |
| Empaquetado local Docker | Técnico | 04/12/2026 | Equipo reportó servicios healthy y acceso a cuatro paneles. |

No se calcula desviación total en días: falta una línea base de fechas planificadas por hito y el registro de compromiso de Sprint 4.

### 2.4 Costos

El presupuesto detallado presenta S/ 11 319 como estimación académica, que incluye costo de oportunidad de horas, infraestructura y contingencia. El Acta de Constitución presenta otra referencia (S/ 0–250). No hay aprobación de una reestimación que concilie ambas cifras ni registro de horas y gastos reales. Por eso el costo final real y la variación quedan **no determinados**. El presupuesto empresarial simulado de inversión no se mezcla con el costo del trabajo académico del equipo.

## 3. Riesgos, incidentes e impedimentos

| ID / asunto | Tipo | Impacto al cierre | Respuesta / situación
|---|---|---|---|
| RSK-02 — curva de aprendizaje de optimización | Riesgo | Elevó la complejidad técnica del motor de rutas. | Se documenta implementación con OR-Tools y validación de escenarios. |
| RSK-03 / RSK-04 — datos externos y cobertura vial | Riesgo | La calidad de la ruta depende de la disponibilidad/cobertura de datos. | Se mantiene manejo de ausencia de tráfico y red determinista para pruebas. |
| RSK-05 — disponibilidad del equipo | Riesgo | Puede concentrar tareas de infraestructura y pruebas en fechas de cierre. | La retrospectiva S4 recomienda equilibrar la carga y reforzar sincronización. |
| IMP-01 — dependencia de OSM en CI | Impedimento | Podía bloquear pruebas automatizadas. | Resuelto usando red determinista y timeout. |
| Staging / PostgreSQL / failover | Impedimento externo | No se acredita ejecución completa en clúster remoto. | Requiere secretos, permisos y entorno de pruebas. |
| Jira y radiadores | Pendiente documental | No se dispone de exportación original para Sprint 4 y gráficos diarios. | Se consignará “No registrado” hasta recibir evidencia del compañero. |

## 4. Evaluación del éxito y cierre

### 4.1 Resultado técnico

El proyecto alcanza un resultado técnico favorable en el entorno local: los módulos principales están integrados, las pruebas documentadas muestran resultados positivos y el equipo informó la ejecución de Docker Compose con los cuatro paneles probados. La demostración debe realizarse sobre el mismo paquete y commit que se entregue.

### 4.2 Satisfacción de interesados

No se adjuntó acta de aceptación del negocio ni del docente. El documento SUS presenta un cálculo de 87 puntos basado en una matriz de diez registros, pero también indica que no se conservaron formularios, actas ni consentimiento que permitan verificar la aplicación real. En consecuencia, no se declara satisfacción de usuarios como resultado comprobado.

### 4.3 Satisfacción del equipo

Las retrospectivas de Sprints 2 y 3 registran una valoración grupal de 4/5. Sprint 4 contiene reflexiones cualitativas, pero no una puntuación numérica. La valoración se reporta como dato parcial y no como encuesta individual.

### 4.4 Transición operativa y cierre administrativo

La documentación técnica de instalación y Docker facilita reproducir el entorno local. Para considerar completa la transición se requiere entregar instrucciones, verificar persistencia, definir responsable de mantenimiento y resguardar credenciales fuera del repositorio. El cierre administrativo requiere adjuntar el video MP4, la evidencia Jira pendiente y el acta de aceptación una vez realizada la presentación.

**Dictamen:** cierre técnico local favorable; cierre académico y aceptación formal pendientes de completar con las evidencias indicadas.


## 5. Soluciones similares

El servicio Route de OSRM calcula un recorrido por la red vial para una secuencia de coordenadas y comunica cuándo una coordenada carece de un segmento transitable asociado. Para el operador de Huancayo, esto tiene una consecuencia práctica. Una línea recta entre dos pedidos podría atravesar una manzana e inducir al conductor a error. La interfaz conserva el orden de paradas y permite reintentar la consulta cuando falta geometría. El comportamiento puede reproducirse en las [pruebas de cartografía](../../frontend/src/services/roadRouting.test.js). [Documentación de OSRM](https://project-osrm.org/docs/v5.24.0/api/)

El ejemplo de distribución de OR-Tools incorpora ventanas de atención y un número limitado de muelles. Dos despachos con el mismo tiempo de viaje pueden tener distinta viabilidad si deben cargar a la misma hora. En EcoLogística la decisión equivalente es comprobar qué vehículo y conductor están disponibles antes de comprometer una entrega. La ocupación de muelles sería una posible extensión si el almacén registra tiempos de carga. [Ejemplo de OR-Tools](https://developers.google.com/optimization/routing/cvrptw_resources)

## 6. Evidencias por competencia

| Criterios de la rúbrica | Evidencia y alcance |
|---|---|
| 2.1 y 2.2. Experiencia y colaboración | La revisión de fuentes de la sección 5 sustenta decisiones del producto. Las [retrospectivas](<../03 Implementacion/Sprint 4/02 Retrospectiva del Sprint V_1_0_0.md>) permiten reconstruir acuerdos colectivos. Cada integrante puede explicar qué aprendió, qué cambió a partir del aporte de otra persona y señalar el cambio correspondiente. |
| 3.1 a 3.3. Diversidad, ética y entorno | La cobertura desigual de cartografía y conectividad puede perjudicar a destinatarios de zonas periféricas. Un fallo de localización requiere contrastar el acceso con quien conoce la zona antes de atribuir una demora al conductor. La dependencia de un proveedor global de mapas introduce una decisión de privacidad sobre qué coordenadas compartir. La demostración usa pedidos ficticios. |
| 4.1 y 4.2. Comprensión y producción escrita | La sección 5 deriva decisiones de dos referencias técnicas. Las secciones 2 a 4 presentan los resultados, sus límites y sus consecuencias para el equipo y para el negocio. |
| 4.3 y 4.4. Exposición y escucha | El [guion](<../05 Video proyecto/README.md>) organiza la demostración. Para la coevaluación, registrar quién expuso, qué decisión defendió, la pregunta formulada, su respuesta y cómo esa respuesta confirmó o modificó la interpretación inicial. La evidencia se obtiene durante el intercambio real. |
| 9.1 y 9.2. Sostenibilidad e impacto | El [informe ambiental](<../03 Implementacion/reduccion del impacto ambiental/01 Informe de reduccion del impacto ambiental V_1_0_0.md>) y las pruebas de caché permiten examinar consumo de recursos. Evitar consultas repetidas reduce solicitudes al proveedor. Para estimar beneficios en reparto hay que comparar recorridos con los mismos pedidos, carga y vehículo, y contrastar después con combustible realmente consumido. |
| 12.1 y 12.2. Restricciones y diseño | Una ruta corta puede incumplir una ventana de entrega o exigir horas adicionales al conductor. Revisar disponibilidad, jornada y capacidad antes del despacho protege al equipo y evita promesas inviables. El costo del ciclo de vida incluye alojamiento, soporte, actualización de mapas, exportación y retiro de datos, además del desarrollo presupuestado en la sección 2.4. Una meta de cero carbono neto requiere inventariar emisiones de reparto y cómputo, medir reducciones y contabilizar emisiones residuales. |

## Control del documento

| Versión | Fecha | Elaboración | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | Consolidación del cierre con evidencia disponible y separación de datos comprobados y pendientes. |
