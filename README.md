# Retail Demand Forecasting

A runnable, **Python standard-library-only** retail demand forecasting
platform: multiple forecasting models, seasonality, anomaly cleaning,
backtesting and automatic model selection, inventory planning, pricing and
promotion analysis, ABC/XYZ segmentation, reporting, JSON/CSV persistence,
an in-memory API-like interface, and a CLI.

No third-party dependencies. No network access required.

## Features

- **8 forecasting methods**: naive, mean, moving average, simple exponential
  smoothing (SES), Holt linear trend, linear regression trend, seasonal naive,
  seasonal trend — plus weighted ensembles and prediction intervals.
- **Backtesting**: MAE, RMSE, MAPE, sMAPE, bias, train/test split,
  walk-forward evaluation, automatic best-method selection.
- **Seasonality**: seasonal indices, deseasonalization, strength, day-of-week profiles.
- **Anomaly detection**: z-score, IQR, spike detection, series cleaning.
- **Inventory**: safety stock by service level, reorder point, EOQ,
  days of cover, order quantity, stockout risk, full inventory plans.
- **Pricing**: price elasticity, demand-at-price, promotion uplift estimation,
  optimal price scan.
- **Segmentation**: ABC (revenue), XYZ (variability), combined ABC-XYZ matrix.
- **Data**: CSV/JSON sales loading, deterministic synthetic data generator.
- **Reporting**: text tables, Markdown reports, JSON reports.
- **Interfaces**: importable API class (`RetailForecastAPI`), pipeline
  (`ForecastPipeline`), and CLI (`python -m retail_forecasting ...`).

## Quick start

```bash
cd project32-retail-demand-forecasting

# Forecast a series
python3 -m retail_forecasting forecast --series "10,12,11,13,12,14,13,15" --horizon 7 --method holt

# Backtest / compare every method
python3 -m retail_forecasting compare --series "10,12,11,13,12,14,13,15,14,16" --test-size 3

# End-to-end demo on synthetic data (auto model selection + inventory + segments)
python3 -m retail_forecasting demo --days 90 --horizon 14

# Statistics and inventory
python3 -m retail_forecasting stats --series "10,12,11,13"
python3 -m retail_forecasting inventory --series "10,12,11,13,12" --on-hand 50

# List methods
python3 -m retail_forecasting methods
```

## Python API

```python
from retail_forecasting import RetailForecastAPI
from retail_forecasting.data_loader import generate_synthetic

api = RetailForecastAPI()
api.create_product({"sku": "SKU-1", "name": "Widget", "unit_cost": 4, "unit_price": 10})
api.create_store({"store_id": "STORE-1", "name": "Central"})
api.add_sales(generate_synthetic(days=90))

print(api.forecast("SKU-1", "STORE-1", horizon=14, method="holt"))
print(api.compare("SKU-1", "STORE-1"))          # ranked backtest results
print(api.inventory("SKU-1", "STORE-1", on_hand=200))
print(api.pipeline(horizon=14))                  # all groups + segments
```

Direct forecasting:

```python
from retail_forecasting import forecast, ensemble_forecast
result = forecast([10, 12, 11, 13, 12, 14], horizon=7, method="ses")
print(result.total(), result.mean(), result.points[0])
```

## Project layout

```
retail_forecasting/
  __init__.py      public exports          __main__.py    CLI entry
  models.py        Product/Store/SaleRecord/ForecastResult
  errors.py        custom exceptions       validation.py  input checks
  statistics.py    mean/median/quantiles/regression/correlation
  time_series.py   moving averages, smoothing, diffs, resampling
  seasonality.py   seasonal indices & profiles
  forecasting.py   8 models + ensembles + intervals
  backtesting.py   metrics, walk-forward, model comparison
  anomaly.py       outlier & spike detection, cleaning
  inventory.py     safety stock, reorder point, EOQ, plans
  pricing.py       elasticity, promotions, price scan
  segmentation.py  ABC / XYZ / ABC-XYZ
  data_loader.py   CSV/JSON loading, synthetic generator
  persistence.py   JSON save/load
  reporting.py     text / Markdown / JSON reports
  pipeline.py      end-to-end orchestration
  api.py           in-memory API-like interface
  cli.py           argparse CLI
tests/             unittest suite (50+ tests)
docs/              architecture, usage, API, methods
examples/          runnable example script + sample CSV
```

## Input format (CSV)

```csv
sku,store_id,day,units,price,promotion
SKU-1,STORE-1,2025-01-01,102,10.0,false
SKU-1,STORE-1,2025-01-02,98,10.0,true
```

```bash
python3 -m retail_forecasting forecast-file examples/sample_sales.csv --sku SKU-1 --store STORE-1
```

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## Design notes

- Every public function validates its inputs and raises typed errors
  (`ValidationError`, `InsufficientDataError`, `NotFoundError`).
- Forecasts are clamped to non-negative demand and carry prediction
  intervals that widen with horizon (`z * sigma * sqrt(step)`).
- The pipeline cleans anomalies, backtests all methods, picks the best by
  RMSE, forecasts, and derives an inventory plan — fully deterministically.
- Persistence is plain JSON; no database or server is required. The API
  class mirrors REST resources so it can be wrapped by any web framework.

## Author

Ammar, AI Engineer.

## License

MIT — see [LICENSE](LICENSE).


---

## 🖼️ Project Snapshot

![Retail Demand Forecasting cover](https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=160&section=header&text=Retail%20Demand%20Forecasting&fontSize=38&fontColor=ffffff&animation=fadeIn)

![Retail Demand Forecasting repository card](https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=retail-demand-forecasting&theme=tokyonight&hide_border=true)

[🌐 Portfolio](https://marbdalftah72-spec.github.io/portfolio/) · [💼 LinkedIn](https://www.linkedin.com/in/ammar-abdelfttah-4279b0325/) · [🐙 GitHub Profile](https://github.com/marbdalftah72-spec)
