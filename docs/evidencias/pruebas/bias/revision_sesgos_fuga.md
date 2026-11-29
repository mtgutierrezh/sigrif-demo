# Revisión de sesgos y fuga de datos

Fecha de revisión: 2026-11-29 (UTC). Esta revisión es documental y de código:
no se recalcularon métricas ni se entrenaron modelos nuevos. Las fuentes son
`ml/REAL_EDA.md`, `ml/real_training_report.md`, `ml/DATASET_CARD.md` y
`scripts/crispdm_real_model.py`.

## 1. Modelo operativo `random-forest-0.2.0`

| Aspecto | Evidencia | Lectura honesta |
|---|---|---|
| Origen de etiquetas | `ml/DATASET_CARD.md`: 3000 registros sintéticos, etiqueta `risk_level` construida con una regla ponderada y umbrales 0,42/0,62 | El modelo aprende la regla del equipo, no el comportamiento real del territorio. |
| Fuga del target | La etiqueta se deriva de las mismas seis variables de entrada (`temperature`, `humidity`, `wind_speed`, `vegetation`, `historical_fires`, `slope`) | No hay fuga temporal porque no hay tiempo, pero sí una dependencia determinista entre entradas y etiqueta. Las métricas miden ajuste a la regla, no capacidad predictiva real. |
| Representatividad | `ml/DATASET_CARD.md`: distribución sintética; no representa la frecuencia real de incendios | No usar para decisiones operativas. |
| Variables | `historical_fires` es un conteo simulado; vegetación y pendiente son estáticas | La ventana temporal y la unidad espacial de incendios históricos siguen sin definirse con datos reales. |

El informe y la interfaz presentan este modelo como demostración académica. La
matriz de pruebas no debe convertirlo en un modelo operativo.

## 2. Modelo experimental CRISP-DM (`conaf-real-baseline-0.1.0`)

### Separación temporal

`scripts/crispdm_real_model.py` construye una fila por `zona × temporada
objetivo`. Para cada temporada objetivo usa exclusivamente temporadas anteriores:

```python
for target_index in range(1, len(seasons)):
    season = seasons[target_index]
    prior_seasons = seasons[:target_index]
    prior_season = prior_seasons[-1]
```

Las variables `prior_*` se calculan con `prior_seasons`; la etiqueta
`fire_next_season` se calcula con los conteos de la temporada objetivo. El clima
es de la temporada previa y su anomalía contra la climatología 1991–2020.
`ml/real_training_report.md` lo declara: «las variables de historia usan
exclusivamente temporadas anteriores a la objetivo» y «no se usa
`historical_fires`, `incendios_*` ni ningún agregado de todo el período».

### Separación espacial y evaluación

- Validación principal: leave-one-season-out (LOSO), 14 temporadas evaluadas.
- Estrés espacial: leave-one-province-out y `StratifiedGroupKFold` por comuna.
- Filas: 7840; positivos: 1500; prevalencia: 0,191.
- PR-AUC LOSO del modelo elegido: 0,635; baseline de prevalencia: 0,191;
  regla histórica: 0,537.
- Brier calibrado out-of-fold: 0,107; ECE: 0,023.

El propio reporte advierte que la selección del modelo y las métricas comparten
los mismos folds LOSO, por lo que las métricas del elegido son optimistas. La
validación espacial es un estrés de generalización, no una estimación de
despliegue.

### Límites de representatividad

- 560 zonas continentales; 3,74 % del área regional de referencia.
- 4638 de 10508 puntos CONAF (44,1 %) caen dentro de alguna zona; 5870 quedan
  fuera. La mediana de distancia de los no asignados a la zona más cercana es
  1,82 km y el p90 es 11,44 km.
- La etiqueta es ocurrencia de al menos un punto de ignición, no área quemada,
  peligro, vulnerabilidad ni prioridad de extinción.
- El combustible es un corte CONAF 2019 y la población es censo 2017; usarlos
  en temporadas anteriores introduce información estática que puede ser futura
  respecto de la temporada objetivo. El reporte lo reconoce como supuesto
  estático fuerte.
- No se usan causas de ignición, caminos, líneas eléctricas ni capacidad de
  respuesta.
- Los puntos CONAF pueden subreportar incendios pequeños y tener precisión de
  coordenadas heterogénea.

## 3. Conclusión

No se encontró una fuga del target en el sentido de usar la etiqueta de la
temporada objetivo como entrada. Sí existen tres riesgos que deben declararse:
la etiqueta sintética del modelo operativo es una función de sus entradas, la
selección y evaluación del modelo experimental comparten folds, y la cobertura
espacial es minoritaria. Ninguna métrica de este documento es nueva; todas
provienen de los artefactos citados.
