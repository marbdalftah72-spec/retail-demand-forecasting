"""Input validation helpers."""
from .errors import ValidationError, InsufficientDataError

def require_non_empty(value, field="value"):
    if value is None or (isinstance(value, str) and not value.strip()):
        raise ValidationError(f"{field} must not be empty")
    return value

def require_positive(value, field="value", allow_zero=False):
    if value is None or (value < 0 if allow_zero else value <= 0):
        raise ValidationError(f"{field} must be {'non-negative' if allow_zero else 'positive'}")
    return value

def validate_series(series, min_length=1):
    if series is None:
        raise ValidationError("series must not be None")
    vals = list(series)
    if len(vals) < min_length:
        raise InsufficientDataError(f"need at least {min_length} points, got {len(vals)}")
    for v in vals:
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            raise ValidationError(f"series values must be numeric, got {v!r}")
        if v < 0:
            raise ValidationError("demand values must be non-negative")
    return [float(v) for v in vals]

def validate_horizon(horizon):
    if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon <= 0:
        raise ValidationError("horizon must be a positive integer")
    if horizon > 366:
        raise ValidationError("horizon must not exceed 366")
    return horizon

def validate_alpha(alpha, field="alpha"):
    if not (0 < alpha <= 1):
        raise ValidationError(f"{field} must be in (0, 1]")
    return alpha

def validate_product(product):
    require_non_empty(product.sku, "sku"); require_non_empty(product.name, "name")
    require_positive(product.unit_cost, "unit_cost", allow_zero=True)
    require_positive(product.unit_price, "unit_price", allow_zero=True)
    require_positive(product.lead_time_days, "lead_time_days")
    return product

def validate_sale(sale):
    require_non_empty(sale.sku, "sku"); require_non_empty(sale.store_id, "store_id")
    require_positive(sale.units, "units", allow_zero=True)
    require_positive(sale.price, "price", allow_zero=True)
    return sale
