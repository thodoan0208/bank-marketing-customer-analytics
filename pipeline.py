from pathlib import Path
import sqlite3, hashlib, json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw/bank-full.csv'; P=ROOT/'data/processed'; R=ROOT/'reports'
VIEWS=['record_metrics','channel_summary','month_summary','contact_summary','segment_summary','prior_summary']
def load():
    d=pd.read_csv(RAW,sep=';')
    d.insert(0,'record_id',range(1,len(d)+1))
    return d
def connect():
    con=sqlite3.connect(':memory:')
    con.executescript((ROOT/'sql/schema.sql').read_text())
    load().to_sql('campaign_records',con,index=False,if_exists='append')
    con.executescript((ROOT/'sql/marts.sql').read_text())
    return con
def main():
    P.mkdir(exist_ok=True,parents=True);R.mkdir(exist_ok=True)
    d=load()
    with connect() as c:
        for v in VIEWS:
            out=pd.read_sql_query('SELECT * FROM '+v,c)
            out.to_csv(P/f'{v}.csv',index=False)
            print(v,len(out))
    quality={'rows':len(d),'columns_original':len(d.columns)-1,'missing_cells':int(d.isna().sum().sum()),'duplicate_exact_rows_excluding_id':int(d.drop(columns='record_id').duplicated().sum()),'unknown_category_counts':{x:int(d[x].eq('unknown').sum()) for x in d.select_dtypes('object')},'pdays_minus_one':int(d.pdays.eq(-1).sum()),'sha256':hashlib.sha256(RAW.read_bytes()).hexdigest()}
    (R/'data_quality.json').write_text(json.dumps(quality,indent=2))
    print(quality)
if __name__=='__main__':main()
