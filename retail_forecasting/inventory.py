"""Inventory planning: safety stock, reorder point, EOQ."""
import math
from .validation import require_positive
from .errors import ValidationError

# Common service-level z values.
Z_TABLE={0.80:0.84,0.85:1.04,0.90:1.28,0.95:1.65,0.975:1.96,0.99:2.33,0.995:2.58}

def z_for_service_level(level):
    if level in Z_TABLE: return Z_TABLE[level]
    if not 0<level<1: raise ValidationError("service level must be in (0,1)")
    # Acklam-style rational approximation of inverse normal CDF.
    # Simplified: interpolate nearest table entries.
    keys=sorted(Z_TABLE)
    if level<keys[0]: return Z_TABLE[keys[0]]*level/keys[0]
    if level>keys[-1]: return Z_TABLE[keys[-1]]
    for lo,hi in zip(keys,keys[1:]):
        if lo<=level<=hi:
            frac=(level-lo)/(hi-lo); return Z_TABLE[lo]+frac*(Z_TABLE[hi]-Z_TABLE[lo])
    return 1.65

def safety_stock(daily_std,lead_time_days,service_level=0.95):
    require_positive(daily_std,"daily_std",allow_zero=True)
    require_positive(lead_time_days,"lead_time_days")
    return z_for_service_level(service_level)*daily_std*math.sqrt(lead_time_days)

def reorder_point(avg_daily_demand,lead_time_days,daily_std=0.0,service_level=0.95):
    require_positive(avg_daily_demand,"avg_daily_demand",allow_zero=True)
    require_positive(lead_time_days,"lead_time_days")
    return avg_daily_demand*lead_time_days+safety_stock(daily_std,lead_time_days,service_level)

def eoq(annual_demand,order_cost,holding_cost_per_unit):
    require_positive(annual_demand,"annual_demand"); require_positive(order_cost,"order_cost")
    require_positive(holding_cost_per_unit,"holding_cost_per_unit")
    return math.sqrt(2*annual_demand*order_cost/holding_cost_per_unit)

def days_of_cover(on_hand,avg_daily_demand):
    require_positive(on_hand,"on_hand",allow_zero=True)
    if avg_daily_demand<=0: return float("inf")
    return on_hand/avg_daily_demand

def order_quantity(forecast_total,on_hand,on_order=0,safety=0):
    return max(0.0, forecast_total+safety-on_hand-on_order)

def stockout_risk(on_hand,forecast_total):
    if forecast_total<=0: return 0.0
    if on_hand>=forecast_total: return 0.0
    return min(1.0,(forecast_total-on_hand)/forecast_total)

def inventory_plan(avg_daily_demand,daily_std,lead_time_days,on_hand,horizon_days,service_level=0.95):
    ss=safety_stock(daily_std,lead_time_days,service_level)
    rop=reorder_point(avg_daily_demand,lead_time_days,daily_std,service_level)
    forecast_total=avg_daily_demand*horizon_days
    return {"safety_stock":ss,"reorder_point":rop,"forecast_total":forecast_total,
            "order_quantity":order_quantity(forecast_total,on_hand,safety=ss),
            "days_of_cover":days_of_cover(on_hand,avg_daily_demand),
            "stockout_risk":stockout_risk(on_hand,forecast_total),
            "needs_reorder":on_hand<=rop}
