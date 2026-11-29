"""Pruebas metamórficas de monotonicidad del modelo de riesgo operativo.

Las relaciones esperadas son de dominio: con todo lo demás constante, más
temperatura, menos humedad, más viento o más vegetación combustible no deberían
reducir la probabilidad de riesgo Alto en promedio. El Random Forest puede
producir inversiones locales en los bordes de sus hojas; por eso la prueba
exige una mejora promedio y acota la caída individual máxima observada.
"""

from __future__ import annotations

import numpy as np
import pytest

from sigrif.ml import risk_model
from sigrif.model_spec import (
    FEATURE_RANGES,
    FEATURES,
    LABEL_TO_INDEX,
    feature_vector,
    synthetic_rows,
)

SAMPLE_SIZE = 160
SAMPLE_SEED = 20261129
MEAN_TOLERANCE = 1e-9
MAX_SINGLE_DROP_TOLERANCE = 0.05

PERTURBATIONS = (
    ("temperature", 5.0, "subir la temperatura 5 °C"),
    ("humidity", -10.0, "bajar la humedad relativa 10 puntos"),
    ("wind_speed", 10.0, "subir el viento 10 km/h"),
    ("vegetation", 0.1, "subir la vegetación combustible 0.10"),
)


def _sample() -> list[dict[str, float]]:
    rows = synthetic_rows(size=SAMPLE_SIZE, seed=SAMPLE_SEED)
    return [{feature: float(row[feature]) for feature in FEATURES} for row in rows]


def _alto_probabilities(rows: list[dict[str, float]]) -> np.ndarray:
    matrix = np.asarray([feature_vector(row) for row in rows], dtype=float)
    classes = [int(label) for label in risk_model._model.classes_]
    alto_index = classes.index(LABEL_TO_INDEX["Alto"])
    return np.asarray(risk_model._model.predict_proba(matrix)[:, alto_index], dtype=float)


def _perturb(row: dict[str, float], feature: str, delta: float) -> dict[str, float]:
    lower, upper = FEATURE_RANGES[feature]
    modified = dict(row)
    modified[feature] = float(min(upper, max(lower, modified[feature] + delta)))
    return modified


def test_batch_probabilities_match_predict_details() -> None:
    rows = _sample()[:5]
    batch = _alto_probabilities(rows)
    for row, probability in zip(rows, batch, strict=True):
        details = risk_model.predict_details(row)
        assert details["probabilities"]["Alto"] == pytest.approx(float(probability), abs=5e-5)


@pytest.mark.parametrize(("feature", "delta", "description"), PERTURBATIONS)
def test_expected_direction_does_not_reduce_alto_probability_on_average(
    feature: str,
    delta: float,
    description: str,
) -> None:
    base_rows = _sample()
    modified_rows = [_perturb(row, feature, delta) for row in base_rows]
    base = _alto_probabilities(base_rows)
    modified = _alto_probabilities(modified_rows)
    differences = modified - base

    assert modified.mean() >= base.mean() + MEAN_TOLERANCE, (
        f"{description} redujo la probabilidad media de Alto: "
        f"{base.mean():.6f} -> {modified.mean():.6f}"
    )
    assert differences.min() >= -MAX_SINGLE_DROP_TOLERANCE, (
        f"{description} produjo una inversión local de {differences.min():.6f}, "
        f"fuera de la tolerancia de {MAX_SINGLE_DROP_TOLERANCE}"
    )
    assert (differences < 0).mean() <= 0.25


def test_combined_adverse_weather_increases_alto_probability_on_average() -> None:
    base_rows = _sample()
    modified_rows = []
    for row in base_rows:
        modified = _perturb(row, "temperature", 5.0)
        modified = _perturb(modified, "humidity", -10.0)
        modified = _perturb(modified, "wind_speed", 10.0)
        modified = _perturb(modified, "vegetation", 0.1)
        modified_rows.append(modified)

    base = _alto_probabilities(base_rows)
    modified = _alto_probabilities(modified_rows)
    assert modified.mean() > base.mean()
    assert modified.mean() - base.mean() >= 0.02
