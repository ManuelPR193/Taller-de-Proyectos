[← Volver al README principal](../../README.md)

# 03. Reporte de Análisis de Valor Ganado (EVM)

**Proyecto:** EcoLogística Huancayo  | **Corte:** 04/12/2026  | **Versión:** 1.1.0

## 1. Estado de la línea base

El análisis EVM requiere una línea base de medición integrada: presupuesto aprobado (BAC), distribución del valor planificado por periodo (PV), regla de reconocimiento del valor ganado (EV) y costo real incurrido (AC). En los archivos revisados hay dos referencias financieras que no están conciliadas: el Acta de Constitución menciona S/ 0–250, mientras que el presupuesto detallado estima S/ 11 319, incluyendo costo de oportunidad y contingencia. Tampoco hay registro de horas reales ni de gastos por sprint.

Por lo tanto, **no se declara una BAC aprobada** y no se calculan índices EVM ficticios. La tabla siguiente deja constancia de la disponibilidad de cada entrada.

| Entrada | Periodo actual | Acumulado actual | Acumulado anterior | Estado y fuente necesaria |
|---|---:|---:|---:|---|
| BAC aprobado | No disponible | No disponible | No disponible | Requiere conciliación y aprobación de una sola base presupuestal. |
| PV | No disponible | No disponible | No disponible | Requiere distribución del BAC por actividad y periodo. |
| EV | No disponible | No disponible | No disponible | Requiere regla de aceptación y valor presupuestal asignado a cada entregable. |
| AC | No disponible | No disponible | No disponible | Requiere horas reales, tarifas acordadas, gastos y comprobantes. |

## 2. Métricas solicitadas y criterio de cálculo

| Indicador | Fórmula | Resultado al corte | Interpretación
|---|---|---|
| Variación del cronograma (SV) | EV − PV | No calculable | Sin EV y PV no se puede cuantificar adelanto o retraso en valor. |
| Variación del costo (CV) | EV − AC | No calculable | Sin EV y AC no se determina ahorro o sobrecosto. |
| Índice de desempeño del cronograma (SPI) | EV / PV | No calculable | No puede determinarse eficiencia de avance frente al plan. |
| Índice de desempeño del costo (CPI) | EV / AC | No calculable | No puede determinarse eficiencia del costo. |

Los puntos de historia de Sprints 1–3 (14, 18 y 28 SP completados) sirven para describir el avance adaptativo. No se convierten a moneda porque no existe una equivalencia aprobada entre SP y presupuesto.

## 3. Avance adaptativo observado (indicador complementario, no EVM)

| Sprint | SP comprometidos | SP completados | Cumplimiento |
|---|---:|---:|---:|
| 1 | 27 | 14 | 51,9 % |
| 2 | 18 | 18 | 100 % |
| 3 | 28 | 28 | 100 % |
| 4 | No registrado | No registrado | No calculable |
| **Total conocido S1–S3** | **73** | **60** | **82,2 %** |

El 82,2 % corresponde únicamente a los puntos completados frente a los comprometidos de los tres primeros sprints. No es el porcentaje de avance presupuestal ni el EV/BAC. Los puntos de Sprint 4 no se incluyen hasta recibir la exportación de Jira.

## 4. Porcentajes respecto al BAC

| Porcentaje | Fórmula | Resultado | Motivo
|---|---|---|
| Planificado | PV / BAC × 100 | No calculable | BAC y PV aprobados no disponibles. |
| Ganado | EV / BAC × 100 | No calculable | BAC y EV reconocidos no disponibles. |
| Gastado | AC / BAC × 100 | No calculable | BAC y AC conciliados no disponibles. |

## 5. Estimación a la conclusión (EAC)

Se presentan las tres fórmulas solicitadas por la consigna. No se obtiene un importe porque sus entradas no están validadas.

| Fórmula | Expresión | Resultado al corte |
|---|---|---|
| EAC 1 | BAC / CPI | No calculable: BAC y CPI no disponibles. |
| EAC 2 | BAC / (CPI × SPI) | No calculable: BAC, CPI y SPI no disponibles. |
| EAC 3 | AC + [(BAC − EV) / (CPI × SPI)] | No calculable: AC, BAC, EV, CPI y SPI no disponibles. |

**Fórmula seleccionada:** ninguna. Elegir una proyección sin CPI/SPI válidos generaría un resultado aparente, no una estimación sustentada. Una vez conciliados los datos, la selección dependerá de si el desempeño futuro se espera similar al costo, al cronograma o a ambos.

## 6. Información necesaria para completar EVM

| Dato | Responsable de aportarlo | Evidencia requerida |
|---|---|---|
| BAC aprobado y reserva | Equipo / responsable de planificación | Presupuesto conciliado y acta de aprobación. |
| PV por sprint | Responsable de planificación | Distribución temporal del presupuesto por entregable. |
| EV por sprint | Responsable de producto | Entregables aceptados, regla de valor y fecha de aceptación. |
| AC por sprint | Equipo | Horas efectivas por integrante, tarifa acordada y gastos. |
| Corte anterior | Equipo | Registro con el mismo método para permitir comparación histórica. |

## Conclusión

La documentación permite comparar puntos de historia de los tres primeros sprints, pero todavía no permite aplicar EVM. Para obtener SV, CV, SPI, CPI y EAC válidos, el equipo debe conciliar primero la base financiera y reunir los datos por periodo. Esta limitación se deja explícita para que el reporte sea defendible y no presente cifras inventadas.


## Control del documento

| Versión | Fecha | Elaboración | Motivo |
|---|---|---|---|
| 1.1.0 | 04/12/2026 | Equipo del proyecto | Consolidación del cierre con evidencia disponible y separación de datos comprobados y pendientes. |
