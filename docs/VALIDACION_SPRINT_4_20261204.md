# Validación del Sprint 4 — 4 de diciembre de 2026

**Proyecto:** EcoLogística Huancayo — Optimizador de Rutas Sostenibles para DistriRápido S.A.C.

**Repositorio:** Taller-de-Proyectos

**Sprint evaluado:** Sprint 4

**Fecha de validación documental:** 04/12/2026

## 1. Objetivo

Verificar los entregables técnicos, las pruebas automatizadas, las mediciones de rendimiento y la documentación de usabilidad correspondientes al Sprint 4 del proyecto EcoLogística Huancayo.

La validación distingue los resultados reproducibles en entorno local de aquellos controles que requieren ejecución en infraestructura externa o evidencias adicionales.

## 2. Alcance de la validación

Se revisaron los siguientes documentos y evidencias:

- Revisión del Sprint.
- Retrospectiva del Sprint.
- Análisis de pruebas E2E, rendimiento y disponibilidad con Playwright.
- Evaluación cuantitativa de usabilidad mediante la escala SUS.
- Evidencia JSON de latencia de API.
- Configuración de los workflows de GitHub Actions.

La revisión se limita a la información disponible en el repositorio y no representa una certificación de funcionamiento en producción.

## 3. Resultados de las pruebas técnicas

### 3.1. Pruebas automatizadas E2E

El informe Playwright registra una ejecución local realizada el 20/11/2026, utilizando Chromium, Firefox y WebKit.

| Navegador | Pruebas aprobadas | Pruebas fallidas |
|---|---:|---:|
| Chromium | 9 | 0 |
| Firefox | 9 | 0 |
| WebKit | 9 | 0 |
| **Total** | **27** | **0** |

Se verificaron los siguientes grupos funcionales:

- Autenticación: visualización del formulario, validación de campos y acceso del usuario de prueba.
- Funcionalidades del negocio: mapa, navegación entre módulos, respuesta de la API y tarjetas del dashboard.
- Calidad operativa: mediciones de navegación, estado de salud HTTP y respuesta ante un fallo simulado de la API.

**Resultado:** 27 pruebas aprobadas y ninguna fallida en la ejecución local documentada.

Esta evidencia no demuestra por sí sola que GitHub Actions haya finalizado correctamente para el commit final.

### 3.2. Pruebas backend y frontend

La retrospectiva registra una ejecución local del 20/11/2026 con los siguientes resultados:

- 54 pruebas backend.
- 90 % de cobertura backend.
- 3 pruebas frontend.
- 27 pruebas Playwright.

Estos resultados se consignan como datos reportados en la retrospectiva. No se atribuyen exclusivamente a cambios implementados durante el Sprint 4.

## 4. Resultados de rendimiento

### 4.1. Latencia de API

Se revisó el archivo `evidencias/api-latency-local.json`, correspondiente a una medición local del 20/11/2026 a las 05:14:26 UTC.

El script realizó 20 solicitudes por endpoint contra FastAPI en `127.0.0.1:8000`.

| Endpoint | Solicitudes | Mediana | p95 | Máximo |
|---|---:|---:|---:|---:|
| GET /api/health | 20 | 1,36 ms | 2,01 ms | 7,29 ms |
| POST /api/v1/auth/login | 20 | 225,72 ms | 252,58 ms | 275,54 ms |
| GET /api/v1/vehicles/ | 20 | 5,78 ms | 6,83 ms | 7,11 ms |

Las mediciones corresponden al entorno local y no incluyen latencia de red pública ni carga concurrente representativa de producción.

### 4.2. Rendimiento de navegación

El informe registra mediciones locales de navegación en los tres motores de navegador. Los resultados dependen de las condiciones de ejecución y no sustituyen una auditoría de rendimiento en producción.

Las ejecuciones de Lighthouse finalizaron con el error `NO_FCP`, por lo que no se obtuvo una puntuación válida.

### 4.3. Disponibilidad y resiliencia

Las pruebas verifican que `GET /api/health` responda HTTP 200 y que el dashboard muestre un mensaje de error ante una interrupción simulada de la API.

No se dispone de una medición de uptime ni de evidencia de recuperación automática ante una desconexión prolongada.

## 5. Evaluación de usabilidad

El documento de usabilidad contiene una matriz de diez respuestas de la escala SUS y su cálculo.

| Indicador | Resultado documentado |
|---|---:|
| Participantes descritos en la matriz | 10 |
| Puntaje SUS promedio | 87,0 / 100 |
| Desviación estándar poblacional | 8,79 |
| Puntaje mínimo | 75,0 |
| Puntaje máximo | 100,0 |

La clasificación consignada en el documento es A+, excelente y altamente aceptable.

Sin embargo, no se encontraron formularios originales, actas, consentimientos ni otros registros que permitan comprobar la aplicación real del cuestionario y la participación efectiva de los diez evaluadores.

Por tanto, el puntaje de 87,0 se considera un resultado aritmético verificable de la matriz documentada, pero la evaluación de campo queda pendiente de corroboración.

### 5.1. Oportunidades de mejora identificadas

- Complementar los colores del mapa con patrones visuales y verificar el contraste.
- Revisar el área táctil del botón de confirmación en dispositivos móviles.
- Evaluar la incorporación de confirmación háptica en el Modo Conductor.

Estas acciones se mantienen como mejoras propuestas mientras no exista evidencia de su implementación y verificación.

## 6. Integración y despliegue continuo

La revisión del Sprint identifica tres workflows separados:

- `ci.yml`: integración y compilación.
- `tests.yml`: ejecución de pruebas.
- `deploy-production.yml`: despliegue.

La existencia de estos archivos permite verificar la configuración documental de los flujos. No se dispone en esta revisión de una ejecución remota satisfactoria que demuestre su funcionamiento completo para el commit final.

El despliegue requiere configurar los secretos `PRODUCTION_DEPLOY_HOOK` y `PRODUCTION_URL`, ejecutar el workflow y conservar el resultado del health check.

## 7. Incidencias y limitaciones

Durante la validación se identificaron las siguientes limitaciones:

1. **Construcción Docker:** el intento local del 23/11/2026 no pudo completarse debido a un problema de resolución DNS al acceder a `auth.docker.io`. Esto no demuestra un defecto del Dockerfile.
2. **Lighthouse:** las ejecuciones locales finalizaron con `NO_FCP` y no generaron una puntuación válida.
3. **Disponibilidad:** no existe una medición externa de uptime.
4. **Usabilidad:** no se dispone de evidencia de campo que respalde la participación efectiva de los diez evaluadores.
5. **Trazabilidad:** no se ha acreditado la correspondencia de las historias US-011 y US-012 con el Sprint 4 mediante backlog, PR o commits verificables.
6. **Demostración:** no se encontró acta, grabación o lista de asistentes que acredite una presentación ante el docente o representantes de DistriRápido S.A.C.
7. **GitHub Actions:** falta conservar evidencia de una ejecución remota satisfactoria asociada al commit que se entregue.

## 8. Matriz de validación

| Criterio | Resultado | Estado |
|---|---|---|
| Workflows CI/CD configurados | Tres archivos identificados | Implementado |
| Pruebas E2E Playwright | 27/27 aprobadas localmente | Verificado localmente |
| Pruebas backend y frontend | 54 backend y 3 frontend reportadas | Documentado |
| Métricas de API | JSON contrastado con el informe | Verificado localmente |
| Evaluación SUS | 87,0/100 en la matriz | Pendiente de evidencia de campo |
| Construcción Docker | Error DNS durante la ejecución | Pendiente |
| Auditoría Lighthouse | Sin puntuación válida | Pendiente |
| Uptime de producción | Sin medición externa | Pendiente |
| Despliegue de producción | Sin ejecución verificable | Pendiente |
| Trazabilidad del backlog | Sin asociación demostrada de historias a commits | Pendiente |
| Demostración a interesados | Sin acta ni grabación | Pendiente |

## 9. Acciones pendientes para el cierre

1. Ejecutar los workflows de GitHub Actions y conservar sus resultados y artefactos.
2. Configurar los secretos de despliegue y verificar el health check en el entorno publicado.
3. Repetir la construcción Docker en un entorno con conectividad disponible.
4. Ejecutar Lighthouse en una URL desplegada y conservar el informe.
5. Implementar un monitor externo y registrar el uptime durante un periodo definido.
6. Adjuntar formularios SUS anonimizados o un acta verificable de aplicación.
7. Relacionar las historias del backlog del Sprint 4 con sus respectivos PR, commits y criterios de aceptación.
8. Conservar el acta o grabación de la demostración a los interesados.

## 10. Conclusión de la validación

La revisión documental y técnica del Sprint 4 permite reconocer un avance verificable en la automatización de pruebas, la integración de herramientas de calidad y la medición local del rendimiento.

La ejecución Playwright registra 27 pruebas aprobadas en Chromium, Firefox y WebKit. Asimismo, las mediciones de latencia de API cuentan con un archivo JSON que respalda los valores consignados en el informe.

No obstante, permanecen pendientes evidencias relacionadas con el despliegue, la disponibilidad en producción, la ejecución remota de los workflows, la aplicación real de la evaluación SUS, la trazabilidad del backlog y la demostración ante los interesados.

**Resultado final: VALIDACIÓN TÉCNICA FAVORABLE CON OBSERVACIONES Y CIERRE INTEGRAL PENDIENTE.**

La aceptación integral del Sprint 4 deberá completarse cuando se incorporen las evidencias externas y de trazabilidad señaladas en este documento.

---

**Documento:** VALIDACION_SPRINT_4_20261204.md
**Proyecto:** EcoLogística Huancayo
**Sprint:** 4
