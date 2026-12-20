"""Retail Demand Forecasting — stdlib-only forecasting toolkit."""
from .models import Product, Store, SaleRecord, ForecastPoint, ForecastResult
from .forecasting import forecast, ensemble_forecast, METHODS
from .api import RetailForecastAPI
from .pipeline import ForecastPipeline
from .errors import ForecastError, ValidationError, InsufficientDataError, NotFoundError

__version__ = "1.0.0"
__all__ = ["Product","Store","SaleRecord","ForecastPoint","ForecastResult","forecast",
           "ensemble_forecast","METHODS","RetailForecastAPI","ForecastPipeline",
           "ForecastError","ValidationError","InsufficientDataError","NotFoundError","__version__"]
