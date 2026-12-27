import unittest
import math
import numpy as np
from scipy import stats
from stats_practice import (
    TestResult, tail_p_value, one_sample_z, two_sample_z, one_sample_t,
    independent_t, paired_t, proportion_z, chi_square_gof,
    chi_square_independence, one_way_anova_summary,
)


class HypothesisTests(unittest.TestCase):
    def assert_result_close(self, result, reference):
        self.assertAlmostEqual(result.statistic, reference.statistic, places=11)
        self.assertAlmostEqual(result.p_value, reference.pvalue, places=11)

    def test_tails(self):
        self.assertAlmostEqual(tail_p_value(1.96,stats.norm),.04999579029644)
        self.assertAlmostEqual(tail_p_value(2,stats.norm,"greater"),stats.norm.sf(2))
        self.assertAlmostEqual(tail_p_value(-2,stats.norm,"less"),stats.norm.sf(2))
        self.assertAlmostEqual(tail_p_value(2,stats.norm,"less")+tail_p_value(2,stats.norm,"greater"),1)
        self.assertEqual(tail_p_value(0,stats.norm),1)

    def test_tail_invalid(self):
        with self.assertRaises(ValueError):
            tail_p_value(0,stats.norm,"bad")

    def test_alpha_validation(self):
        for alpha in [0,1,-1,float("nan")]:
            with self.assertRaises(ValueError):
                TestResult(1,.05).decision(alpha)
        self.assertEqual(TestResult(1,.05).decision(.05),"Reject H0")

    def test_one_sample_z(self):
        r=one_sample_z(504,500,12,36)
        self.assertEqual(r.statistic,2)
        self.assertAlmostEqual(r.p_value,2*stats.norm.sf(2))
        self.assertEqual(r.decision(),"Reject H0")

    def test_z_one_sided(self):
        self.assertAlmostEqual(one_sample_z(496,500,12,36,"less").p_value,stats.norm.cdf(-2))
        self.assertAlmostEqual(one_sample_z(504,500,12,36,"greater").p_value,stats.norm.sf(2))

    def test_two_sample_z(self):
        r=two_sample_z(52,50,4,5,64,100)
        self.assertAlmostEqual(r.statistic,2/math.sqrt(.5))
        self.assertAlmostEqual(r.p_value,2*stats.norm.sf(r.statistic))

    def test_z_invalid_input(self):
        for args in [(1,0,0,10),(1,0,1,0),(1,0,1,2.5),(float("nan"),0,1,10)]:
            with self.assertRaises(ValueError):
                one_sample_z(*args)

    def test_t_old_reversed_decision(self):
        r=one_sample_t(74,70,8,16)
        self.assertEqual(r.df,15)
        self.assertAlmostEqual(r.p_value,.06394500728472015)
        self.assertEqual(r.decision(),"Fail to reject H0")
        self.assertEqual(one_sample_t(74,70,8,16,"greater").decision(),"Reject H0")

    def test_t_sample_size_regression(self):
        r=one_sample_t(5.4,6,1.2,16,"less")
        self.assertEqual(r.df,15)
        self.assertAlmostEqual(r.p_value,.03197250364236019)

    def test_t_raw_reference(self):
        sample=np.array([72,68,75,70,69,74,71,66,73,72])
        for alt in ["two-sided","less","greater"]:
            r=one_sample_t(sample.mean(),70,sample.std(ddof=1),len(sample),alt)
            self.assert_result_close(r,stats.ttest_1samp(sample,70,alternative=alt))

    def test_t_invalid_input(self):
        for args in [(1,0,0,10),(1,0,1,1),(1,0,-1,4)]:
            with self.assertRaises(ValueError):
                one_sample_t(*args)

    def test_welch_reference(self):
        r=independent_t(75,70,8,10,20,25)
        self.assert_result_close(r,stats.ttest_ind_from_stats(75,8,20,70,10,25,equal_var=False))
        self.assertAlmostEqual(r.df,42.9988358556461,places=8)

    def test_pooled_old_denominator(self):
        r=independent_t(75,70,8,10,20,25,equal_var=True)
        self.assertEqual(r.df,43)
        self.assertAlmostEqual(r.statistic,1.8174763425293559)
        self.assertAlmostEqual(r.p_value,.07611659551853377)
        self.assert_result_close(r,stats.ttest_ind_from_stats(75,8,20,70,10,25,equal_var=True))

    def test_independent_raw(self):
        a,b=np.array([28,32,30,35,29,31,33,30]),np.array([34,36,32,38,35,37,33,36])
        for equal in [False,True]:
            for alt in ["two-sided","less","greater"]:
                r=independent_t(a.mean(),b.mean(),a.std(ddof=1),b.std(ddof=1),len(a),len(b),
                                equal_var=equal,alternative=alt)
                ref=stats.ttest_ind(a,b,equal_var=equal,alternative=alt)
                self.assert_result_close(r,ref)
                self.assertAlmostEqual(r.df,ref.df)

    def test_independent_invalid(self):
        for args in [(1,0,0,0,3,4),(1,0,-1,2,3,4),(1,0,1,2,1,4)]:
            with self.assertRaises(ValueError):
                independent_t(*args)

    def test_paired_reference(self):
        before,after=[60,65,70,55,75],[70,68,78,60,80]
        r=paired_t(before,after)
        self.assertEqual(r.df,4)
        self.assert_result_close(r,stats.ttest_rel(after,before))

    def test_paired_direction(self):
        a,b=[1,2,3],[3,4,6]
        self.assertAlmostEqual(paired_t(a,b,"greater").p_value,paired_t(b,a,"less").p_value)

    def test_paired_invalid(self):
        for a,b in [([1],[2]),([1,2],[1]),([1,2],[3,4]),([1,float("nan")],[2,3])]:
            with self.assertRaises(ValueError):
                paired_t(a,b)

    def test_proportion(self):
        r=proportion_z(16,200,.05)
        self.assertAlmostEqual(r.statistic,(.08-.05)/math.sqrt(.05*.95/200))
        self.assertAlmostEqual(r.p_value,2*stats.norm.sf(abs(r.statistic)))

    def test_proportion_invalid_or_sparse(self):
        for args in [(16,10,.05),(1,10,0),(1,20,.01),(1.5,100,.5)]:
            with self.assertRaises(ValueError):
                proportion_z(*args)


class ChiSquareTests(unittest.TestCase):
    def test_goodness_of_fit(self):
        r,expected=chi_square_gof([4,8,5,7,3,9])
        np.testing.assert_array_equal(expected,[6]*6)
        self.assertAlmostEqual(r.statistic,4.666666666666667)
        self.assertEqual(r.df,5)
        self.assertAlmostEqual(r.p_value,stats.chisquare([4,8,5,7,3,9]).pvalue)

    def test_goodness_nonuniform(self):
        r,e=chi_square_gof([10,20,30],[15,15,30])
        self.assertAlmostEqual(r.statistic,stats.chisquare([10,20,30],[15,15,30]).statistic)

    def test_goodness_invalid(self):
        for a,b in [([1,2],[1,1]),([0,0],None),([-1,2],None),([1],None),([1,2],[0,3])]:
            with self.assertRaises(ValueError):
                chi_square_gof(a,b)

    def test_independence_2x2(self):
        table=[[20,80],[70,30]]
        for correction in [False,True]:
            r,e=chi_square_independence(table,correction=correction)
            ref=stats.chi2_contingency(table,correction=correction)
            self.assertEqual(r.df,ref.dof)
            self.assertAlmostEqual(r.p_value,ref.pvalue)
            np.testing.assert_allclose(e,ref.expected_freq)

    def test_independence_2x3_old_return_order(self):
        table=[[30,20,10],[20,25,15]]
        r,expected=chi_square_independence(table)
        self.assertEqual(r.df,2)
        self.assertEqual(expected.shape,(2,3))
        np.testing.assert_allclose(expected.sum(axis=0),np.sum(table,axis=0))
        self.assertAlmostEqual(r.p_value,stats.chi2_contingency(table,correction=False).pvalue)

    def test_independence_invalid(self):
        for table in [[[1,2]],[[0,0],[1,2]],[[1,-1],[2,3]],[[1.2,2],[3,4]]]:
            with self.assertRaises(ValueError):
                chi_square_independence(table)


class AnovaTests(unittest.TestCase):
    def test_anova_raw_reference(self):
        groups=[np.array([60,65,62,63]),np.array([70,75,72,73]),np.array([80,85,82,83])]
        r,d=one_way_anova_summary([len(g) for g in groups],[g.mean() for g in groups],[g.std(ddof=1) for g in groups])
        ref=stats.f_oneway(*groups)
        self.assertEqual(r.df,(2,9))
        self.assertAlmostEqual(r.statistic,ref.statistic)
        self.assertAlmostEqual(r.p_value,ref.pvalue)
        self.assertAlmostEqual(d["ss_between"]+d["ss_within"],np.sum((np.concatenate(groups)-np.mean(np.concatenate(groups)))**2))

    def test_anova_summary(self):
        r,d=one_way_anova_summary([15,18,20],[190,180,170],[12,10,14])
        self.assertEqual(r.df,(2,50))
        self.assertAlmostEqual(d["grand_mean"],(15*190+18*180+20*170)/53)
        self.assertGreater(r.statistic,0)
        self.assertTrue(0<d["eta_squared"]<1)

    def test_anova_equal_means(self):
        r,d=one_way_anova_summary([4,5],[10,10],[1,2])
        self.assertEqual(r.statistic,0)
        self.assertEqual(r.p_value,1)
        self.assertEqual(d["eta_squared"],0)

    def test_anova_invalid(self):
        for n,m,s in [([1,2],[1,2],[1,1]),([2,2],[1],[1,2]),([2,2],[1,2],[0,0]),([2,2],[1,2],[-1,1])]:
            with self.assertRaises(ValueError):
                one_way_anova_summary(n,m,s)


if __name__ == "__main__":
    unittest.main()
