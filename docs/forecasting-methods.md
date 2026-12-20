# Forecasting methods

| Method | Idea | Best for |
|---|---|---|
| `naive` | repeat last value | random-walk demand |
| `mean` | historical average | stable demand |
| `moving_average` | average of last *window* | noisy, level demand |
| `ses` | exponentially weighted level (alpha) | level demand, recent-weighted |
| `holt` | level + trend (alpha, beta) | trending demand |
| `linear_trend` | OLS regression on time | steady linear growth/decline |
| `seasonal_naive` | repeat last season (period) | strong weekly seasonality |
| `seasonal_trend` | deseasonalize, trend, reseasonalize | trend + seasonality |
| ensemble | weighted average of methods | robustness |

## Metrics
MAE (units), RMSE (penalizes large errors), MAPE/sMAPE (%), bias
(systematic over/under-forecasting). Model selection uses RMSE on a
held-out tail; `walk_forward` evaluates one-step-ahead over the history.

## Inventory formulas
- Safety stock = `z(service level) * daily_std * sqrt(lead_time)`
- Reorder point = `avg_daily * lead_time + safety_stock`
- EOQ = `sqrt(2 * annual_demand * order_cost / holding_cost)`
