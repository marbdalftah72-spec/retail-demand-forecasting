"""Runnable demo: python3 examples/run_demo.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from retail_forecasting import RetailForecastAPI
from retail_forecasting.data_loader import generate_synthetic

def main():
    api = RetailForecastAPI()
    api.create_product({"sku": "SKU-1", "name": "Widget", "unit_cost": 4, "unit_price": 10})
    api.create_store({"store_id": "STORE-1", "name": "Central"})
    api.add_sales(generate_synthetic(days=90))
    print("health:", api.health())
    print("best methods:", [r["method"] for r in api.compare("SKU-1", "STORE-1")[:3]])
    fc = api.forecast("SKU-1", "STORE-1", horizon=7, method="holt")
    print("7-day forecast total:", round(fc["total"], 2))
    print("inventory:", {k: round(v, 2) if isinstance(v, float) else v
                         for k, v in api.inventory("SKU-1", "STORE-1", on_hand=200).items()})

if __name__ == "__main__":
    main()
