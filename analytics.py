import numpy as np
import pandas as pd
import optuna
from sklearn.ensemble import IsolationForest
from sklearn.model_selection import TimeSeriesSplit
from sklearn.linear_model import Ridge
from sklearn.metrics import r2_score
from statsmodels.tsa.holtwinters import Holt
from statsmodels.stats.diagnostic import acorr_ljungbox

def signals(df):
    x=df.pct_change(12,fill_method=None)*100
    x.CallRate=df.CallRate.diff(12)
    x=x.dropna()
    past=x.shift().rolling(60)
    z=((x-past.mean())/past.std().replace(0,np.nan)).dropna()
    votes=[]
    for seed in [7,23,42]:
        model=IsolationForest(random_state=seed,contamination=.05).fit(z.iloc[:-12])
        votes.append(model.predict(z.tail(12))==-1)
    adverse=z.copy()
    adverse.Industry*=-1
    score=adverse.clip(lower=0).max(axis=1)
    log=pd.DataFrame({'Pressure':pd.cut(score,[-1,1,2,np.inf],labels=['Low','Medium','High']),
                      'Largest deviation':z.abs().idxmax(axis=1),'Peak |z|':z.abs().max(axis=1),
                      'Forest votes':np.sum(votes,axis=0)},index=z.tail(12).index)
    log['Unusual']=(log['Forest votes']>=2)|(log['Peak |z|']>=3)
    return x,z,log

def forecast(series):
    y=series.to_numpy()
    train=y[:-12]
    def predict(a,kind,alpha=1):
        if kind=='Last value': return a[-1]
        if kind=='Holt': return Holt(a,damped_trend=True,initialization_method='estimated').fit().forecast(1)[0]
        windows=np.lib.stride_tricks.sliding_window_view(a,13)
        return Ridge(alpha).fit(windows[:,:12],windows[:,12]).predict(a[-12:][None])[0]
    def loss(kind,alpha=1):
        errors=[]
        for _,test in TimeSeriesSplit(n_splits=3,test_size=6).split(train):
            errors.extend(abs(train[i]-predict(train[:i],kind,alpha)) for i in test)
        return np.mean(errors)
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    study=optuna.create_study(sampler=optuna.samplers.TPESampler(seed=7))
    study.optimize(lambda t:loss('Ridge',t.suggest_float('alpha',.01,1000,log=True)),n_trials=15)
    alpha=study.best_params['alpha']
    cv={'Last value':loss('Last value'),'Ridge':study.best_value,'Holt':loss('Holt')}
    best=min(cv,key=cv.get)
    rows={}
    for k in cv:
        pred=np.array([predict(y[:i],k,alpha) for i in range(len(train),len(y))])
        e=y[-12:]-pred
        rows[k]=[cv[k],abs(e).mean(),np.sqrt(np.mean(e**2)),r2_score(y[-12:],pred)]
        if k==best:
            p=acorr_ljungbox(e,lags=[3]).lb_pvalue.iloc[0]
    future=list(y)
    for _ in range(6):
        future.append(predict(np.array(future),best,alpha))
    f=pd.Series(future[-6:],index=pd.date_range(series.index[-1],periods=7,freq='MS')[1:])
    return best,f,pd.DataFrame(rows,index=['CV MAE','MAE','RMSE','R²']).T,p,alpha
