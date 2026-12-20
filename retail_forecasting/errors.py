"""Custom exceptions for retail demand forecasting."""

class ForecastError(Exception):
    """Base error."""

class ValidationError(ForecastError, ValueError):
    """Invalid input data."""

class InsufficientDataError(ForecastError):
    """Not enough history to forecast."""

class NotFoundError(ForecastError, KeyError):
    """Requested entity not found."""

class PersistenceError(ForecastError):
    """Save/load failure."""
