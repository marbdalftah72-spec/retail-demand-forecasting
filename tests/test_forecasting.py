import unittest
from retail_forecasting.forecasting import *
from retail_forecasting.errors import ValidationError

S=[10,12,11,13,12,14,13,15,14,16,15,17,16,18]

class TestForecasting(unittest.TestCase):
    def test_naive(self): self.assertEqual(naive_forecast(S,3)[0].value,18)
    def test_naive_len(self): self.assertEqual(len(naive_forecast(S,5)),5)
    def test_mean(self): self.assertAlmostEqual(mean_forecast([10,20],1)[0].value,15)
    def test_moving_average(self): self.assertAlmostEqual(moving_average_forecast([1,2,3,4],1,window=2)[0].value,3.5)
    def test_ses_constant(self): self.assertAlmostEqual(ses_forecast([5,5,5],2)[0].value,5)
    def test_ses_alpha_one(self): self.assertAlmostEqual(ses_forecast([1,9],1,alpha=1)[0].value,9)
    def test_holt_trend_up(self):
        pts=holt_forecast([10,12,14,16,18],3); self.assertGreater(pts[-1].value,pts[0].value)
    def test_linear_trend(self): self.assertAlmostEqual(linear_trend_forecast([0,10,20],1)[0].value,30,places=5)
    def test_seasonal_naive(self):
        pts=seasonal_naive_forecast([1,2,3,4,5,6,7],7,period=7)
        self.assertEqual([p.value for p in pts],[1,2,3,4,5,6,7])
    def test_seasonal_trend_len(self): self.assertEqual(len(seasonal_trend_forecast(S*2,7,period=7)),7)
    def test_intervals(self):
        p=ses_forecast(S,3)[-1]; self.assertLessEqual(p.lower,p.value); self.assertGreaterEqual(p.upper,p.value)
    def test_non_negative(self): self.assertTrue(all(p.value>=0 for p in holt_forecast([10,5,1],5)))
    def test_forecast_dispatch(self):
        r=forecast(S,4,method="holt",sku="A",store_id="S1")
        self.assertEqual(r.method,"holt"); self.assertEqual(len(r.points),4)
    def test_unknown_method(self):
        with self.assertRaises(ValidationError): forecast(S,3,method="nope")
    def test_bad_horizon(self):
        with self.assertRaises(ValidationError): naive_forecast(S,0)
    def test_empty_series(self):
        with self.assertRaises(Exception): naive_forecast([],3)
    def test_negative_series(self):
        with self.assertRaises(ValidationError): naive_forecast([1,-2],3)
    def test_ensemble(self): self.assertEqual(len(ensemble_forecast(S,4)),4)
    def test_ensemble_weights(self):
        pts=ensemble_forecast([10,10,10],2,methods=("naive","mean"),weights=[3,1])
        self.assertAlmostEqual(pts[0].value,10)
    def test_result_total_mean_peak(self):
        r=forecast([10,10],3,method="naive")
        self.assertEqual(r.total(),30); self.assertEqual(r.mean(),10); self.assertEqual(r.peak().value,10)
    def test_methods_registry(self): self.assertGreaterEqual(len(METHODS),8)

if __name__=="__main__": unittest.main()
