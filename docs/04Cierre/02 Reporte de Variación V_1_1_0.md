[â† Volver al README principal](../../README.md)

# 02. Reporte de VariaciÃ³n

**Proyecto:** EcoLogÃ­stica Huancayo  | **Periodo:** Sprints 1â€“4  | **Corte:** 04/12/2026  | **VersiÃ³n:** 1.1.0

## PropÃ³sito y mÃ©todo

Este reporte compara lo previsto con lo que estÃ¡ documentado como resultado. Se utilizan puntos de historia para analizar el avance adaptativo, fechas de los informes para identificar cortes y pruebas para valorar calidad. Los puntos de historia no se convierten a soles ni sustituyen horas trabajadas. **N/D** significa que la fuente no contiene el dato necesario; no significa cero ni incumplimiento.

## 1. VariaciÃ³n de cronograma

| Aspecto | Planificado | Resultado documentado | VariaciÃ³n | Causa identificada | Respuesta / seguimiento |
|---|---|---|---|---|---|
| Enfoque global | 4 iteraciones / 14 semanas. | Informes de S1 (25/09), S2 (09/10), S3 (30/10) y pruebas S4 (20/11/2026). | DÃ­as de adelanto/retraso: N/D. | El acta expresa semanas relativas y no se dispone de una lÃ­nea base calendario con fechas y dependencias. | Consolidar inicio/fin por hito y aprobar calendario actualizado. |
| Sprint 1 | 27 SP. | 14 SP completados. | -13 SP; cumplimiento 51,9 %. | EN-01 y EN-03 necesitaban infraestructura externa para validar autoescalamiento y failover. | Separar implementaciÃ³n local de aceptaciÃ³n en staging y gestionar la dependencia desde planificaciÃ³n. |
| Sprint 2 | 18 SP. | 18 SP completados. | 0 SP; cumplimiento 100 %. | No se registra desviaciÃ³n en el informe. | Mantener pruebas de restricciones, pedido urgente y averÃ­a; conservar resultados reproducibles. |
| Sprint 3 | 28 SP. | 28 SP completados. | 0 SP; cumplimiento 100 %. | El equipo tuvo que ajustar CI por dependencia de OSM; se registra soluciÃ³n con red determinista. | Mantener fixtures y timeout para que las pruebas no dependan de la disponibilidad de un tercero. |
| Sprint 4 | Puntos de compromiso: No registrado. | 27 pruebas E2E locales aprobadas, mÃ¡s informe de usabilidad y revisiÃ³n tÃ©cnica. | No calculable en SP. | No se adjuntÃ³ exportaciÃ³n final de Jira/backlog. | El integrante encargado incorporarÃ¡ los datos de Jira. No reconstruirlos como si fueran originales. |

**Lectura del cronograma:** el primer sprint cerrÃ³ por debajo del compromiso en puntos, mientras que los sprints 2 y 3 alcanzaron los puntos reportados. La evidencia disponible no permite afirmar que el proyecto completo terminÃ³ antes o despuÃ©s de la fecha prevista, porque falta la comparaciÃ³n de fechas reales contra fechas base y el registro de Sprint 4.

## 2. VariaciÃ³n de costo

| Aspecto | Planificado | Real | VariaciÃ³n | Causa | Respuesta
|---|---|---|---|---|
| Presupuesto acadÃ©mico | Acta: referencia S/ 0â€“250. Presupuesto detallado: estimaciÃ³n S/ 11 319. | No hay partes de horas, comprobantes ni registro de consumo conciliado. | No calculable. | Se usaron bases distintas: desembolso y costo de oportunidad no estÃ¡n diferenciados ni aprobados como una Ãºnica BAC. | Aprobar una base de mediciÃ³n y documentar las horas/gastos reales por sprint. |
| Recursos humanos | 560 horas estimadas; S/ 10 190 de costo de oportunidad. | Horas reales por integrante: No registrado. | No calculable. | No existe timesheet o registro consolidado de dedicaciÃ³n. | Crear registro de horas retrospectivo solo si existen datos verificables; no estimar como si fueran horas efectivas. |
| Herramientas | Licencias previstas en planes gratuitos: S/ 0. | Comprobantes/consumo: No registrado. | No calculable. | El uso de un plan gratuito no acredita que no existan excedentes o costos indirectos. | Adjuntar estado de consumo o declarar que no se midiÃ³. |
| Infraestructura | S/ 100 de margen estimado. | Gasto efectivo: No registrado. | No calculable. | No se adjuntÃ³ factura ni extracto. | Registrar cargos reales y separar costo acadÃ©mico de infraestructura de producciÃ³n. |
| Contingencia | S/ 1 029 estimados (10 % del subtotal). | Uso y saldo: No registrado. | No calculable. | No existe control de consumo de reserva. | Mantener la reserva como estimaciÃ³n hasta su conciliaciÃ³n. |

## 3. VariaciÃ³n de calidad

| Criterio | Resultado planificado | Resultado real documentado | VariaciÃ³n | Causa / anÃ¡lisis | Respuesta |
|---|---|---|---|---|---|
| Backend | Umbral de cobertura de referencia â‰¥80 % en CI. | 54 pruebas aprobadas; cobertura reportada entre 89 % y 90 % en distintas validaciones locales. | Sobre el umbral en las mediciones informadas. | Los reportes corresponden a ejecuciones locales fechadas; no se deben mezclar como una Ãºnica corrida. | Adjuntar artefacto de la ejecuciÃ³n final que se entregarÃ¡ y su commit. |
| Frontend | Pruebas y compilaciÃ³n correctas. | 3 pruebas frontend aprobadas y build Vite correcto en validaciÃ³n local. | Sin desviaciÃ³n observada en esa ejecuciÃ³n. | La prueba local no sustituye CI remoto. | Conservar salida de test y build asociada al commit final. |
| AceptaciÃ³n funcional | Criterios de aceptaciÃ³n por historias y pruebas de navegador. | Sprint 3: 12/12 pruebas de aceptaciÃ³n; Sprint 4: 27/27 E2E (9 por motor: Chromium, Firefox, WebKit). | 0 fallos en las ejecuciones reportadas. | Pruebas locales con datos controlados; no demuestran usuarios reales ni producciÃ³n. | Repetir con el paquete final y adjuntar reporte. |
| Rendimiento de algoritmo | SoluciÃ³n para 150 pedidos y 15 vehÃ­culos en â‰¤45 s. | 18,806 s en la prueba documentada. | 26,194 s por debajo del lÃ­mite; cumple en ese escenario. | Resultado de benchmark especÃ­fico; no extrapolar a cargas distintas. | Repetir con configuraciÃ³n y dataset versionados. |
| ConexiÃ³n lenta | Vista esencial â‰¤5 s con 3G simulado. | 2,997 s. | 2,003 s por debajo del lÃ­mite. | MediciÃ³n de laboratorio. | Registrar perfil de red y equipo en futuras corridas. |
| Accesibilidad | 0 violaciones crÃ­ticas A/AA en el caso probado. | 0 violaciones reportadas con axe-core en el escenario documentado. | Cumple en ese conjunto de pantallas. | No representa auditorÃ­a manual de todas las vistas. | Completar revisiÃ³n de teclado, lector de pantalla y pantallas restantes. |
| Ãndice espacial | ReducciÃ³n de CPU â‰¥15 %. | R*Tree redujo 98,94 % en benchmark local (2,9375 s a 0,0312 s, 400 consultas repetidas). | Supera el umbral en el benchmark. | ComparaciÃ³n local y acotada a la consulta probada. | Repetir con base y volumen representativos. |

## 4. Acciones correctivas y preventivas

1. **PlanificaciÃ³n:** aprobar una lÃ­nea base con fechas de calendario, dependencias y criterios de aceptaciÃ³n por hito.
2. **Costo:** conciliar el acta y el presupuesto detallado, distinguir desembolso de costo de oportunidad y registrar AC.
3. **Calidad:** asociar pruebas, capturas y resultados al commit de entrega; diferenciar resultados locales y CI remoto.
4. **Trazabilidad:** incorporar exportaciÃ³n Jira cuando estÃ© disponible; hasta entonces, indicar â€œNo registradoâ€.
5. **Cierre:** guardar el MP4 y el acta de aceptaciÃ³n solo despuÃ©s de realizar la demostraciÃ³n y obtener la conformidad correspondiente.

## ConclusiÃ³n

La variaciÃ³n mÃ¡s clara en la ejecuciÃ³n adaptativa estÃ¡ en el Sprint 1 (-13 SP), mientras que Sprints 2 y 3 cumplieron los puntos informados. En calidad, las pruebas locales disponibles muestran resultados favorables. En costos y variaciÃ³n global del calendario no existe informaciÃ³n suficiente para calcular desviaciones sin introducir supuestos no aprobados.


## Control del documento

| VersiÃ³n | Fecha | ElaboraciÃ³n | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | ConsolidaciÃ³n del cierre con evidencia disponible y separaciÃ³n de datos comprobados y pendientes. |
