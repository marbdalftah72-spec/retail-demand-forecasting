import unittest, math
from retail_forecasting.inventory import *
from retail_forecasting.pricing import *
from retail_forecasting.segmentation import *
from retail_forecasting.backtesting import *

class TestInventory(unittest.TestCase):
    def test_z_95(self): self.assertEqual(z_for_service_level(0.95),1.65)
    def test_safety_stock(self): self.assertAlmostEqual(safety_stock(10,4,0.95),33.0)
    def test_reorder_point(self): self.assertAlmostEqual(reorder_point(10,7,0),70)
    def test_eoq(self): self.assertAlmostEqual(eoq(1000,50,2),math.sqrt(50000))
    def test_days_cover(self): self.assertEqual(days_of_cover(100,10),10)
    def test_days_cover_inf(self): self.assertEqual(days_of_cover(100,0),float("inf"))
    def test_order_qty(self): self.assertEqual(order_quantity(100,30,on_order=10,safety=5),65)
    def test_order_qty_floor(self): self.assertEqual(order_quantity(10,100),0)
    def test_stockout(self): self.assertAlmostEqual(stockout_risk(50,100),0.5)
    def test_plan(self):
        p=inventory_plan(10,2,7,on_hand=10,horizon_days=14)
        self.assertTrue(p["needs_reorder"]); self.assertEqual(p["forecast_total"],140)

class TestPricing(unittest.TestCase):
    def test_elasticity(self): self.assertAlmostEqual(price_elasticity(100,90,10,11),-1.0)
    def test_demand_at_price(self): self.assertAlmostEqual(demand_at_price(100,10,11,-1),90)
    def test_promo_uplift(self): self.assertEqual(promotion_uplift(100,20),120)
    def test_estimate_uplift(self): self.assertAlmostEqual(estimate_promotion_uplift([120],[100]),20)
    def test_profit(self): self.assertEqual(gross_profit(10,20,5),150)
    def test_optimal_scan(self):
        best=optimal_price_scan(100,10,4); self.assertIn("price",best)
    def test_discount(self): self.assertEqual(discount_pct(100,80),20)

class TestSegmentation(unittest.TestCase):
    def test_abc(self):
        abc=abc_classification({"A":800,"B":150,"C":50}); self.assertEqual(abc["A"],"A")
    def test_xyz(self):
        xyz=xyz_classification({"stable":[10,10,10],"wild":[1,100,1]})
        self.assertEqual(xyz["stable"],"X"); self.assertEqual(xyz["wild"],"Z")
    def test_matrix(self):
        m=abc_xyz_matrix({"A":100},{"A":[10,10]}); self.assertEqual(m["A"],"AX")
    def test_top(self): self.assertEqual(top_skus({"a":1,"b":9},1),["b"])
    def test_summary(self): self.assertEqual(segment_summary({"a":"AX","b":"AX"})["AX"],2)

class TestBacktest(unittest.TestCase):
    def test_mae(self): self.assertEqual(mae([10,10],[12,8]),2)
    def test_rmse(self): self.assertAlmostEqual(rmse([0],[3]),3)
    def test_mape(self): self.assertAlmostEqual(mape([100],[110]),10)
    def test_smape_zero(self): self.assertEqual(smape([10],[10]),0)
    def test_bias(self): self.assertEqual(bias([10],[12]),2)
    def test_split(self): self.assertEqual(train_test_split([1,2,3,4],1),([1,2,3],[4]))
    def test_backtest(self):
        r=backtest([10]*20,"naive",test_size=5); self.assertEqual(r["mae"],0)
    def test_compare_sorted(self):
        rows=compare_methods([10,11,12,13,14,15,16,17,18,19],test_size=3)
        self.assertLessEqual(rows[0]["rmse"],rows[-1]["rmse"])
    def test_best_method(self): self.assertIsInstance(best_method([10]*20,test_size=5),str)
    def test_walk_forward(self):
        r=walk_forward([10]*20,"naive",min_train=10); self.assertEqual(r["mae"],0)

if __name__=="__main__": unittest.main()
