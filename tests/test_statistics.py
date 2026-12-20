import unittest
from retail_forecasting.statistics import *
from retail_forecasting.time_series import *
from retail_forecasting.seasonality import *
from retail_forecasting.anomaly import *

class TestStats(unittest.TestCase):
    def test_mean(self): self.assertEqual(mean([1,2,3]),2)
    def test_median_odd(self): self.assertEqual(median([3,1,2]),2)
    def test_median_even(self): self.assertEqual(median([1,2,3,4]),2.5)
    def test_stdev_zero(self): self.assertEqual(stdev([5,5,5]),0)
    def test_variance(self): self.assertAlmostEqual(variance([2,4]),1)
    def test_cv(self): self.assertAlmostEqual(coefficient_of_variation([10,10]),0)
    def test_quantile(self): self.assertEqual(quantile([0,10],0.5),5)
    def test_summarize_keys(self):
        s=summarize([1,2,3]); self.assertEqual(s["count"],3); self.assertEqual(s["sum"],6)
    def test_correlation_perfect(self): self.assertAlmostEqual(correlation([1,2,3],[2,4,6]),1)
    def test_regression(self):
        slope,intercept=linear_regression([0,1,2],[1,3,5])
        self.assertAlmostEqual(slope,2); self.assertAlmostEqual(intercept,1)

class TestTimeSeries(unittest.TestCase):
    def test_moving_average(self): self.assertEqual(moving_average([1,2,3,4],2),[1.5,2.5,3.5])
    def test_weighted(self): self.assertEqual(weighted_moving_average([10,20],[1,3]),[17.5])
    def test_exp_smoothing(self): self.assertEqual(exponential_smoothing([10,10],0.5),[10,10])
    def test_differences(self): self.assertEqual(differences([1,3,6]),[2,3])
    def test_growth(self): self.assertEqual(growth_rates([100,110]),[0.1])
    def test_cumulative(self): self.assertEqual(cumulative([1,2,3]),[1,3,6])
    def test_resample(self): self.assertEqual(resample_sum([1,2,3,4,5],2),[3,7,5])
    def test_fill_forward(self): self.assertEqual(fill_missing([1,None,3]),[1,1,3])
    def test_fill_mean(self): self.assertEqual(fill_missing([0,None,10],"mean"),[0,5,10])
    def test_fill_zero(self): self.assertEqual(fill_missing([None,2],"zero"),[0,2])

class TestSeasonalityAnomaly(unittest.TestCase):
    def test_indices_average_one(self):
        idx=seasonal_indices([10,20]*7,2); self.assertAlmostEqual(sum(idx)/len(idx),1,places=6)
    def test_indices_pattern(self):
        idx=seasonal_indices([10,20]*7,2); self.assertLess(idx[0],idx[1])
    def test_deseasonalize(self):
        out=deseasonalize([10,20]*7,2); self.assertTrue(all(abs(v-15)<0.01 for v in out))
    def test_strength(self): self.assertGreater(seasonal_strength([10,20]*7,2),0)
    def test_apply(self): self.assertEqual(apply_seasonality([100,100],[0.5,1.5]),[50,150])
    def test_iqr_anomaly(self): self.assertIn(9,iqr_anomalies([10]*9+[1000]))
    def test_zscore_anomaly(self): self.assertTrue(zscore_anomalies([10]*20+[500],threshold=2))
    def test_spike(self): self.assertEqual(spike_detection([10,10,30]),[2])
    def test_clean(self):
        cleaned=clean_series([10]*9+[1000]); self.assertLess(cleaned[-1],100)
    def test_report(self): self.assertIn("iqr",anomaly_report([1,2,3,100]))

if __name__=="__main__": unittest.main()
