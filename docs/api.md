# API reference (`RetailForecastAPI`)

In-memory, dict-in/dict-out interface mirroring REST resources.

## Products
- `create_product(dict) -> dict` (raises on duplicate SKU)
- `get_product(sku)`, `list_products()`, `delete_product(sku)`

## Stores
- `create_store(dict)`, `get_store(store_id)`, `list_stores()`

## Sales
- `add_sale(dict|SaleRecord)`, `add_sales(list)`, `list_sales(sku=None, store_id=None)`
- `series(sku, store_id) -> list[float]`, `revenue() -> dict`

## Forecasting
- `methods() -> list[str]`
- `forecast(sku, store_id, horizon=14, method="ses", **kw) -> dict`
- `compare(sku, store_id, test_size=7) -> ranked backtest rows`
- `pipeline(horizon=14, method="auto") -> full multi-group result`
- `inventory(sku, store_id, on_hand, horizon_days, lead_time_days, service_level)`
- `health() -> {"status": "ok", counts...}`

Errors: `ValidationError`, `InsufficientDataError`, `NotFoundError`
(all subclasses of `ForecastError`).
