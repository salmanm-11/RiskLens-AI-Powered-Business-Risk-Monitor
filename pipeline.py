from pathlib import Path
import duckdb
import pandas as pd
import numpy as np

IDS=dict(CPI='INDCPIALLMINMEI',WPI='WPIATT01INM661N',Industry='INDPRINTO01IXOBM',USDINR='EXINUS',CallRate='IRSTCI01INM156N')
FILE=Path(__file__).parent/'data/monthly.csv'

def clean(raw):
    df=raw.apply(pd.to_numeric,errors='raise').sort_index()
    if df.index.has_duplicates or not df.index.is_month_start.all():
        raise ValueError('Use unique month starts')
    start=max(v.first_valid_index() for _,v in df.items())
    end=min(v.last_valid_index() for _,v in df.items())
    df=df.loc[start:end].asfreq('MS').ffill(limit=1)
    if len(df)<120 or not np.isfinite(df).all().all() or (df.drop(columns='CallRate')<=0).any().any():
        raise ValueError('Invalid levels, gaps or insufficient history')
    return df

def load():
    monthly=clean(pd.read_csv(FILE,index_col=0,parse_dates=True)[list(IDS)])
    with duckdb.connect(str(FILE.with_suffix('.duckdb'))) as db:
        db.register('incoming',monthly.reset_index())
        db.execute('create or replace table indicators as select * from incoming')
        return db.sql('select * from indicators order by month').df().set_index('month').asfreq('MS')

if __name__=='__main__':
    import sys
    def fetch(id):
        url=f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={id}'
        return pd.read_csv(Path(sys.argv[1])/id if len(sys.argv)>1 else url,index_col=0,parse_dates=True)[id]
    raw=pd.DataFrame({k:fetch(v) for k,v in IDS.items()}).loc['2000':]
    clean(raw).rename_axis('month').to_csv(FILE)
    print(load().tail())
