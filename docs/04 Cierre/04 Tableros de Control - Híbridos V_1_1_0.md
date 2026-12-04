[← Volver al README principal](../../README.md)

# 04. Tableros de Control Híbridos

**Proyecto:** EcoLogística Huancayo  | **Actualización:** corte 04/12/2026  | **Versión:** 1.1.0

## 1. Propósito y selección de indicadores

El tablero resume el estado del proyecto sin saturarlo. Se eligieron indicadores que permiten responder tres preguntas: qué funcionalidades están disponibles, qué tan sólida es la evidencia de calidad y qué aspectos administrativos siguen pendientes. Para la parte adaptativa se muestran puntos de historia de Sprints 1–3. Para la parte predictiva se conserva el estado de cronograma, costos y riesgos. El EVM se presenta como no calculable hasta disponer de una BAC y datos de costo/valor ganado conciliados.

| Interesado | Necesidad de información | Indicador elegido | Frecuencia propuesta
|---|---|---|---|
| Docente | Verificar avance y cumplimiento de entregables. | Estado RAG, documentos entregados y evidencia de pruebas. | En cada corte y antes de sustentación. |
| Equipo de desarrollo | Conocer avance y calidad de los incrementos. | SP por sprint, pruebas aprobadas y defectos corregidos. | Al cierre de cada sprint. |
| Responsable de producto/negocio | Conocer el estado funcional del sistema. | Módulos implementados, flujo operativo y pendientes de aceptación. | En revisión del incremento. |
| Responsable de gestión | Controlar cronograma y costos. | Hitos, BAC/PV/EV/AC y riesgos. | Mensual y al cierre de sprint, cuando existan datos. |

## 2. Semáforo RAG por componente

![Semáforo de cierre](evidencias/semaforo_cierre.svg)

| Componente | Enfoque | Estado | Justificación
|---|---|---|---|
| Módulos y flujo funcional | Adaptativo | 🟢 Verde | Funciones principales presentes y cuatro paneles probados por el equipo en Docker local el 04/12. |
| Pruebas automatizadas locales | Adaptativo | 🟢 Verde | Informes registran 54 backend, 3 frontend y 27 E2E; asociar resultados al commit final. |
| Empaquetado Docker | Predictivo/técnico | 🟢 Verde | El equipo reportó servicios Compose healthy y persistencia local. No representa despliegue público. |
| Cronograma global | Predictivo | 🟡 Ámbar | No hay fechas base completas para calcular variación en días/ruta crítica. |
| Costos y EVM | Predictivo | 🔴 Rojo | Presupuesto no conciliado y AC no registrado; índices EVM no calculables. |
| Jira / radiadores originales | Adaptativo | 🟡 Ámbar | Evidencia exportada no incorporada; se marcará No registrado hasta recibirla. |
| Video y aceptación | Cierre | 🟡 Ámbar | No se encontró MP4 ni acta firmada en el paquete revisado. |

## 3. Tendencia del avance adaptativo

![Puntos comprometidos y completados](evidencias/avance_sp_sprints_1_3.svg)

| Sprint | Comprometidos | Completados | Cumplimiento |
|---|---:|---:|---:|
| S1 | 27 | 14 | 51,9 % |
| S2 | 18 | 18 | 100 % |
| S3 | 28 | 28 | 100 % |
| S4 | No registrado | No registrado | No calculable |

**Interpretación:** después del primer sprint, los informes S2 y S3 registran el cumplimiento de los puntos comprometidos. La serie no incluye S4 porque no hay exportación de Jira. El gráfico se reconstruyó a partir de los informes de sprint; no es una captura del tablero de Jira.

## 4. Flujo acumulado

![Flujo acumulado de SP](evidencias/flujo_acumulado_sp.svg)

Al terminar S3, los tres sprints conocidos acumulan 73 SP comprometidos y 60 SP completados. La diferencia de 13 SP proviene del Sprint 1. Este acumulado no representa trabajo restante diario ni cambios de alcance; por ello no debe presentarse como Burnup o Burndown oficial.

## 5. Indicadores de calidad y operación

| Indicador | Resultado documentado | Lectura
|---|---:|---|
| Pruebas backend | 54 aprobadas | Suite local reportada en validaciones del repositorio. |
| Cobertura backend | 89–90 % según corte | Ambas cifras aparecen en ejecuciones diferentes; no se combinan como una sola corrida. |
| Pruebas frontend | 3 aprobadas | Pruebas unitarias locales reportadas. |
| Pruebas E2E | 27/27 aprobadas | Nueve casos por navegador en Chromium, Firefox y WebKit, el 20/11/2026. |
| Rendimiento de optimización | 18,806 s para 150 pedidos/15 vehículos | Por debajo del límite documentado de 45 s en el escenario ensayado. |
| Carga 3G simulada | 2,997 s | Por debajo del umbral de 5 s en el escenario ensayado. |
| Índice R*Tree | Reducción 98,94 % CPU | Benchmark local de 400 consultas repetidas. |

## 6. EVM y costo

Los indicadores PV, EV, AC, SV, CV, SPI, CPI y EAC no se muestran como valores numéricos porque falta una BAC aprobada y no existe AC conciliado. La tarjeta de costos debe permanecer en rojo hasta que se apruebe la base y se registren horas/gastos. Ver el [Reporte EVM](03%20Reporte%20de%20An%C3%A1lisis%20de%20Valor%20Ganado%20-%20EVM%20V_1_1_0.md).

## 7. Limitaciones y decisiones

- Las cifras de pruebas son resultados locales registrados, no métricas de disponibilidad productiva.
- El índice de sostenibilidad de rutas es una estimación basada en factores configurados, no una medición directa de emisiones reales.
- No se presenta burbuja SPI/CPI/CSI porque los índices EVM y CSI no tienen fuentes verificables al corte.
- Los radiadores originales de Jira se incorporarán cuando el compañero entregue la exportación; no se fabrican capturas.


## Control del documento

| Versión | Fecha | Elaboración | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | Consolidación del cierre con evidencia disponible y separación de datos comprobados y pendientes. |
