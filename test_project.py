import unittest
from analytics import *
from pipeline import load,clean

class Checks(unittest.TestCase):
    def setUp(self):
        self.df=load()

    def test_validation(self):
        with self.assertRaises(ValueError):
            clean(pd.concat([self.df,self.df.tail(1)]))
        a=self.df.copy()
        a.iloc[10,0]=np.nan
        self.assertEqual(clean(a).iloc[10,0],a.iloc[9,0])

    def test_forecasts(self):
        for key in self.df:
            best,f,t,p,a=forecast(self.df[key])
            self.assertEqual(len(f),6)
            self.assertTrue(np.isfinite(f).all() and np.isfinite(t).all().all())
            print(key,best,t.loc[best].round(3).to_dict())

    def test_holdout(self):
        s=self.df.CPI.copy()
        before=forecast(s)
        s.iloc[-12:]+=1
        after=forecast(s)
        pd.testing.assert_series_equal(before[2]['CV MAE'],after[2]['CV MAE'])
        self.assertEqual(before[4],after[4])

    def test_signals(self):
        log=signals(self.df)[2]
        self.assertEqual(len(log),12)
        self.assertTrue(log['Forest votes'].between(0,3).all())

    def test_dashboard(self):
        from streamlit.testing.v1 import AppTest
        app=AppTest.from_file('app.py',default_timeout=60).run()
        assert not app.exception
        app.selectbox[0].select('Industry').run()
        assert not app.exception and len(app.metric)==5
        app.toggle[0].set_value(True).run()
        assert not app.exception and not app.metric
        app.toggle[0].set_value(False).run()
        assert not app.exception and len(app.metric)==5

if __name__=='__main__':
    unittest.main()
