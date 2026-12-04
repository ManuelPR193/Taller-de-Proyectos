[← Volver al README principal](../../README.md)

# 02. Reporte de Variación

**Proyecto:** EcoLogística Huancayo  | **Periodo:** Sprints 1–4  | **Corte:** 04/12/2026  | **Versión:** 1.1.0

## Propósito y método

Este reporte compara lo previsto con lo que está documentado como resultado. Se utilizan puntos de historia para analizar el avance adaptativo, fechas de los informes para identificar cortes y pruebas para valorar calidad. Los puntos de historia no se convierten a soles ni sustituyen horas trabajadas. **N/D** significa que la fuente no contiene el dato necesario; no significa cero ni incumplimiento.

## 1. Variación de cronograma

| Aspecto | Planificado | Resultado documentado | Variación | Causa identificada | Respuesta / seguimiento |
|---|---|---|---|---|---|
| Enfoque global | 4 iteraciones / 14 semanas. | Informes de S1 (25/09), S2 (09/10), S3 (30/10) y pruebas S4 (20/11/2026). | Días de adelanto/retraso: N/D. | El acta expresa semanas relativas y no se dispone de una línea base calendario con fechas y dependencias. | Consolidar inicio/fin por hito y aprobar calendario actualizado. |
| Sprint 1 | 27 SP. | 14 SP completados. | -13 SP; cumplimiento 51,9 %. | EN-01 y EN-03 necesitaban infraestructura externa para validar autoescalamiento y failover. | Separar implementación local de aceptación en staging y gestionar la dependencia desde planificación. |
| Sprint 2 | 18 SP. | 18 SP completados. | 0 SP; cumplimiento 100 %. | No se registra desviación en el informe. | Mantener pruebas de restricciones, pedido urgente y avería; conservar resultados reproducibles. |
| Sprint 3 | 28 SP. | 28 SP completados. | 0 SP; cumplimiento 100 %. | El equipo tuvo que ajustar CI por dependencia de OSM; se registra solución con red determinista. | Mantener fixtures y timeout para que las pruebas no dependan de la disponibilidad de un tercero. |
| Sprint 4 | Puntos de compromiso: No registrado. | 27 pruebas E2E locales aprobadas, más informe de usabilidad y revisión técnica. | No calculable en SP. | No se adjuntó exportación final de Jira/backlog. | El integrante encargado incorporará los datos de Jira. No reconstruirlos como si fueran originales. |

**Lectura del cronograma:** el primer sprint cerró por debajo del compromiso en puntos, mientras que los sprints 2 y 3 alcanzaron los puntos reportados. La evidencia disponible no permite afirmar que el proyecto completo terminó antes o después de la fecha prevista, porque falta la comparación de fechas reales contra fechas base y el registro de Sprint 4.

## 2. Variación de costo

| Aspecto | Planificado | Real | Variación | Causa | Respuesta
|---|---|---|---|---|
| Presupuesto académico | Acta: referencia S/ 0–250. Presupuesto detallado: estimación S/ 11 319. | No hay partes de horas, comprobantes ni registro de consumo conciliado. | No calculable. | Se usaron bases distintas: desembolso y costo de oportunidad no están diferenciados ni aprobados como una única BAC. | Aprobar una base de medición y documentar las horas/gastos reales por sprint. |
| Recursos humanos | 560 horas estimadas; S/ 10 190 de costo de oportunidad. | Horas reales por integrante: No registrado. | No calculable. | No existe timesheet o registro consolidado de dedicación. | Crear registro de horas retrospectivo solo si existen datos verificables; no estimar como si fueran horas efectivas. |
| Herramientas | Licencias previstas en planes gratuitos: S/ 0. | Comprobantes/consumo: No registrado. | No calculable. | El uso de un plan gratuito no acredita que no existan excedentes o costos indirectos. | Adjuntar estado de consumo o declarar que no se midió. |
| Infraestructura | S/ 100 de margen estimado. | Gasto efectivo: No registrado. | No calculable. | No se adjuntó factura ni extracto. | Registrar cargos reales y separar costo académico de infraestructura de producción. |
| Contingencia | S/ 1 029 estimados (10 % del subtotal). | Uso y saldo: No registrado. | No calculable. | No existe control de consumo de reserva. | Mantener la reserva como estimación hasta su conciliación. |

## 3. Variación de calidad

| Criterio | Resultado planificado | Resultado real documentado | Variación | Causa / análisis | Respuesta |
|---|---|---|---|---|---|
| Backend | Umbral de cobertura de referencia ≥80 % en CI. | 54 pruebas aprobadas; cobertura reportada entre 89 % y 90 % en distintas validaciones locales. | Sobre el umbral en las mediciones informadas. | Los reportes corresponden a ejecuciones locales fechadas; no se deben mezclar como una única corrida. | Adjuntar artefacto de la ejecución final que se entregará y su commit. |
| Frontend | Pruebas y compilación correctas. | 3 pruebas frontend aprobadas y build Vite correcto en validación local. | Sin desviación observada en esa ejecución. | La prueba local no sustituye CI remoto. | Conservar salida de test y build asociada al commit final. |
| Aceptación funcional | Criterios de aceptación por historias y pruebas de navegador. | Sprint 3: 12/12 pruebas de aceptación; Sprint 4: 27/27 E2E (9 por motor: Chromium, Firefox, WebKit). | 0 fallos en las ejecuciones reportadas. | Pruebas locales con datos controlados; no demuestran usuarios reales ni producción. | Repetir con el paquete final y adjuntar reporte. |
| Rendimiento de algoritmo | Solución para 150 pedidos y 15 vehículos en ≤45 s. | 18,806 s en la prueba documentada. | 26,194 s por debajo del límite; cumple en ese escenario. | Resultado de benchmark específico; no extrapolar a cargas distintas. | Repetir con configuración y dataset versionados. |
| Conexión lenta | Vista esencial ≤5 s con 3G simulado. | 2,997 s. | 2,003 s por debajo del límite. | Medición de laboratorio. | Registrar perfil de red y equipo en futuras corridas. |
| Accesibilidad | 0 violaciones críticas A/AA en el caso probado. | 0 violaciones reportadas con axe-core en el escenario documentado. | Cumple en ese conjunto de pantallas. | No representa auditoría manual de todas las vistas. | Completar revisión de teclado, lector de pantalla y pantallas restantes. |
| Índice espacial | Reducción de CPU ≥15 %. | R*Tree redujo 98,94 % en benchmark local (2,9375 s a 0,0312 s, 400 consultas repetidas). | Supera el umbral en el benchmark. | Comparación local y acotada a la consulta probada. | Repetir con base y volumen representativos. |

## 4. Acciones correctivas y preventivas

1. **Planificación:** aprobar una línea base con fechas de calendario, dependencias y criterios de aceptación por hito.
2. **Costo:** conciliar el acta y el presupuesto detallado, distinguir desembolso de costo de oportunidad y registrar AC.
3. **Calidad:** asociar pruebas, capturas y resultados al commit de entrega; diferenciar resultados locales y CI remoto.
4. **Trazabilidad:** incorporar exportación Jira cuando esté disponible; hasta entonces, indicar “No registrado”.
5. **Cierre:** guardar el MP4 y el acta de aceptación solo después de realizar la demostración y obtener la conformidad correspondiente.

## Conclusión

La variación más clara en la ejecución adaptativa está en el Sprint 1 (-13 SP), mientras que Sprints 2 y 3 cumplieron los puntos informados. En calidad, las pruebas locales disponibles muestran resultados favorables. En costos y variación global del calendario no existe información suficiente para calcular desviaciones sin introducir supuestos no aprobados.


## Control del documento

| Versión | Fecha | Elaboración | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | Consolidación del cierre con evidencia disponible y separación de datos comprobados y pendientes. |
