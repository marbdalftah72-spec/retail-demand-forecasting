"""Pricing, elasticity and promotion effects."""
from .validation import require_positive
from .errors import ValidationError

def price_elasticity(q1,q2,p1,p2):
    if q1==0 or p1==0 or p2==p1: raise ValidationError("cannot compute elasticity")
    return ((q2-q1)/q1)/((p2-p1)/p1)

def demand_at_price(base_demand,base_price,new_price,elasticity=-1.0):
    require_positive(base_price,"base_price"); require_positive(new_price,"new_price")
    require_positive(base_demand,"base_demand",allow_zero=True)
    return max(0.0, base_demand*(1+elasticity*(new_price-base_price)/base_price))

def promotion_uplift(base_demand,uplift_pct):
    require_positive(base_demand,"base_demand",allow_zero=True)
    return base_demand*(1+uplift_pct/100)

def estimate_promotion_uplift(promo_units,regular_units):
    if not promo_units or not regular_units: raise ValidationError("both groups required")
    promo=sum(promo_units)/len(promo_units); regular=sum(regular_units)/len(regular_units)
    if regular==0: return 0.0
    return (promo-regular)/regular*100

def revenue(units,price): return units*price
def gross_profit(units,price,cost): return units*(price-cost)

def optimal_price_scan(base_demand,base_price,cost,elasticity=-1.5,prices=None):
    if prices is None:
        prices=[base_price*f for f in (0.7,0.8,0.9,1.0,1.1,1.2,1.3,1.5)]
    rows=[]
    for p in prices:
        units=demand_at_price(base_demand,base_price,p,elasticity)
        rows.append({"price":p,"units":units,"revenue":revenue(units,p),"profit":gross_profit(units,p,cost)})
    return max(rows,key=lambda r:r["profit"]) if rows else None

def discount_pct(original,sale):
    require_positive(original,"original")
    return (original-sale)/original*100
