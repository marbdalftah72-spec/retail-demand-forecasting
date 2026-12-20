# Architecture

## Layers

1. **Domain** — `models.py`, `errors.py`, `validation.py`.
2. **Math core** — `statistics.py`, `time_series.py`, `seasonality.py`.
3. **Forecasting** — `forecasting.py` (8 models + ensembles), `backtesting.py`
   (metrics, walk-forward, comparison), `anomaly.py`.
4. **Business** — `inventory.py`, `pricing.py`, `segmentation.py`.
5. **IO** — `data_loader.py`, `persistence.py`, `reporting.py`.
6. **Orchestration / interfaces** — `pipeline.py`, `api.py`, `cli.py`.

Dependencies point downward only: interfaces depend on business/forecasting,
which depend on the math core and domain. Nothing depends on the CLI.

## Data flow (pipeline)

```
records -> group by (sku, store) -> clean anomalies -> backtest all methods
        -> pick best by RMSE -> forecast + intervals -> inventory plan
        -> ABC/XYZ segments -> dict / JSON / Markdown report
```

## Key decisions

- **Stdlib only**: `dataclasses`, `csv`, `json`, `argparse`, `math`, `random`.
- **Determinism**: synthetic data uses a seeded RNG; all models are closed-form.
- **Validation first**: negative demand, bad horizons/alphas and empty series
  raise typed errors instead of producing silent nonsense.
- **Intervals**: `value ± 1.96 * sigma * sqrt(step)`, floored at zero.
