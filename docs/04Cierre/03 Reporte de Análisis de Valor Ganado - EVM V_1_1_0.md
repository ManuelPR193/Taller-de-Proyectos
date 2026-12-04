[â† Volver al README principal](../../README.md)

# 03. Reporte de AnÃ¡lisis de Valor Ganado (EVM)

**Proyecto:** EcoLogÃ­stica Huancayo  | **Corte:** 04/12/2026  | **VersiÃ³n:** 1.1.0

## 1. Estado de la lÃ­nea base

El anÃ¡lisis EVM requiere una lÃ­nea base de mediciÃ³n integrada: presupuesto aprobado (BAC), distribuciÃ³n del valor planificado por periodo (PV), regla de reconocimiento del valor ganado (EV) y costo real incurrido (AC). En los archivos revisados hay dos referencias financieras que no estÃ¡n conciliadas: el Acta de ConstituciÃ³n menciona S/ 0â€“250, mientras que el presupuesto detallado estima S/ 11 319, incluyendo costo de oportunidad y contingencia. Tampoco hay registro de horas reales ni de gastos por sprint.

Por lo tanto, **no se declara una BAC aprobada** y no se calculan Ã­ndices EVM ficticios. La tabla siguiente deja constancia de la disponibilidad de cada entrada.

| Entrada | Periodo actual | Acumulado actual | Acumulado anterior | Estado y fuente necesaria |
|---|---:|---:|---:|---|
| BAC aprobado | No disponible | No disponible | No disponible | Requiere conciliaciÃ³n y aprobaciÃ³n de una sola base presupuestal. |
| PV | No disponible | No disponible | No disponible | Requiere distribuciÃ³n del BAC por actividad y periodo. |
| EV | No disponible | No disponible | No disponible | Requiere regla de aceptaciÃ³n y valor presupuestal asignado a cada entregable. |
| AC | No disponible | No disponible | No disponible | Requiere horas reales, tarifas acordadas, gastos y comprobantes. |

## 2. MÃ©tricas solicitadas y criterio de cÃ¡lculo

| Indicador | FÃ³rmula | Resultado al corte | InterpretaciÃ³n
|---|---|---|
| VariaciÃ³n del cronograma (SV) | EV âˆ’ PV | No calculable | Sin EV y PV no se puede cuantificar adelanto o retraso en valor. |
| VariaciÃ³n del costo (CV) | EV âˆ’ AC | No calculable | Sin EV y AC no se determina ahorro o sobrecosto. |
| Ãndice de desempeÃ±o del cronograma (SPI) | EV / PV | No calculable | No puede determinarse eficiencia de avance frente al plan. |
| Ãndice de desempeÃ±o del costo (CPI) | EV / AC | No calculable | No puede determinarse eficiencia del costo. |

Los puntos de historia de Sprints 1â€“3 (14, 18 y 28 SP completados) sirven para describir el avance adaptativo. No se convierten a moneda porque no existe una equivalencia aprobada entre SP y presupuesto.

## 3. Avance adaptativo observado (indicador complementario, no EVM)

| Sprint | SP comprometidos | SP completados | Cumplimiento |
|---|---:|---:|---:|
| 1 | 27 | 14 | 51,9 % |
| 2 | 18 | 18 | 100 % |
| 3 | 28 | 28 | 100 % |
| 4 | No registrado | No registrado | No calculable |
| **Total conocido S1â€“S3** | **73** | **60** | **82,2 %** |

El 82,2 % corresponde Ãºnicamente a los puntos completados frente a los comprometidos de los tres primeros sprints. No es el porcentaje de avance presupuestal ni el EV/BAC. Los puntos de Sprint 4 no se incluyen hasta recibir la exportaciÃ³n de Jira.

## 4. Porcentajes respecto al BAC

| Porcentaje | FÃ³rmula | Resultado | Motivo
|---|---|---|
| Planificado | PV / BAC Ã— 100 | No calculable | BAC y PV aprobados no disponibles. |
| Ganado | EV / BAC Ã— 100 | No calculable | BAC y EV reconocidos no disponibles. |
| Gastado | AC / BAC Ã— 100 | No calculable | BAC y AC conciliados no disponibles. |

## 5. EstimaciÃ³n a la conclusiÃ³n (EAC)

Se presentan las tres fÃ³rmulas solicitadas por la consigna. No se obtiene un importe porque sus entradas no estÃ¡n validadas.

| FÃ³rmula | ExpresiÃ³n | Resultado al corte |
|---|---|---|
| EAC 1 | BAC / CPI | No calculable: BAC y CPI no disponibles. |
| EAC 2 | BAC / (CPI Ã— SPI) | No calculable: BAC, CPI y SPI no disponibles. |
| EAC 3 | AC + [(BAC âˆ’ EV) / (CPI Ã— SPI)] | No calculable: AC, BAC, EV, CPI y SPI no disponibles. |

**FÃ³rmula seleccionada:** ninguna. Elegir una proyecciÃ³n sin CPI/SPI vÃ¡lidos generarÃ­a un resultado aparente, no una estimaciÃ³n sustentada. Una vez conciliados los datos, la selecciÃ³n dependerÃ¡ de si el desempeÃ±o futuro se espera similar al costo, al cronograma o a ambos.

## 6. InformaciÃ³n necesaria para completar EVM

| Dato | Responsable de aportarlo | Evidencia requerida |
|---|---|---|
| BAC aprobado y reserva | Equipo / responsable de planificaciÃ³n | Presupuesto conciliado y acta de aprobaciÃ³n. |
| PV por sprint | Responsable de planificaciÃ³n | DistribuciÃ³n temporal del presupuesto por entregable. |
| EV por sprint | Responsable de producto | Entregables aceptados, regla de valor y fecha de aceptaciÃ³n. |
| AC por sprint | Equipo | Horas efectivas por integrante, tarifa acordada y gastos. |
| Corte anterior | Equipo | Registro con el mismo mÃ©todo para permitir comparaciÃ³n histÃ³rica. |

## ConclusiÃ³n

La documentaciÃ³n permite comparar puntos de historia de los tres primeros sprints, pero todavÃ­a no permite aplicar EVM. Para obtener SV, CV, SPI, CPI y EAC vÃ¡lidos, el equipo debe conciliar primero la base financiera y reunir los datos por periodo. Esta limitaciÃ³n se deja explÃ­cita para que el reporte sea defendible y no presente cifras inventadas.


## Control del documento

| VersiÃ³n | Fecha | ElaboraciÃ³n | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | ConsolidaciÃ³n del cierre con evidencia disponible y separaciÃ³n de datos comprobados y pendientes. |
