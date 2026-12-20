# Usage

## CLI commands

| Command | Purpose |
|---|---|
| `forecast --series "10,12,..." --horizon 7 --method holt --format text\|json\|markdown` | Forecast one series |
| `compare --series "..." --test-size 7` | Backtest and rank all methods |
| `demo --days 90 --horizon 14 --seed 42` | Full pipeline on synthetic data |
| `stats --series "..."` | Descriptive statistics as JSON |
| `inventory --series "..." --on-hand 50 --lead-time 7` | Inventory plan |
| `forecast-file data.csv --sku SKU-1 --store STORE-1` | Forecast from CSV/JSON |
| `methods` | List forecasting methods |

## Choosing a method

- Flat/noisy demand: `ses` or `moving_average`.
- Clear trend: `holt` or `linear_trend`.
- Strong weekly pattern: `seasonal_naive` / `seasonal_trend` (period 7).
- Unsure: use the pipeline/`compare` — it backtests and picks by RMSE.

## Example

See `examples/run_demo.py` and `examples/sample_sales.csv`.
