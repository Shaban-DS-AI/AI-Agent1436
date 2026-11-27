import io, re, json
import pandas as pd
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url

SUPPORTED = {'.csv','.xlsx','.xls','.json','.parquet'}
def load_upload(uploaded_file):
    name=uploaded_file.name.lower(); raw=uploaded_file.getvalue()
    if name.endswith('.csv'):
        try: return {'Sheet1':pd.read_csv(io.BytesIO(raw))}
        except UnicodeDecodeError: return {'Sheet1':pd.read_csv(io.BytesIO(raw),encoding='latin-1')}
    if name.endswith(('.xlsx','.xls')): return pd.read_excel(io.BytesIO(raw),sheet_name=None)
    if name.endswith('.json'):
        obj=json.loads(raw.decode('utf-8-sig'))
        if isinstance(obj,dict) and obj and all(isinstance(v,list) for v in obj.values()):
            try: return {'Sheet1':pd.DataFrame(obj)}
            except Exception: pass
        return {'Sheet1':pd.json_normalize(obj if isinstance(obj,list) else [obj])}
    if name.endswith('.parquet'): return {'Sheet1':pd.read_parquet(io.BytesIO(raw))}
    raise ValueError('Supported: CSV, XLSX, XLS, JSON, Parquet')
def _url(url):
    parsed=make_url(url)
    if parsed.drivername.startswith('sqlite') and parsed.database and parsed.database!=':memory:':
        return f'sqlite:///file:{parsed.database}?mode=ro&uri=true'
    return url
def list_tables(url):
    e=create_engine(_url(url),pool_pre_ping=True)
    try:return inspect(e).get_table_names()
    finally:e.dispose()
def load_table(url,table):
    if not re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',table): raise ValueError('Invalid table name')
    e=create_engine(_url(url),pool_pre_ping=True)
    try:
        if table not in inspect(e).get_table_names(): raise ValueError('Table not found')
        q=e.dialect.identifier_preparer.quote(table)
        with e.connect() as c:return pd.read_sql_query(text(f'SELECT * FROM {q}'),c)
    finally:e.dispose()
def validate_select_sql(sql):
    s=re.sub(r'/\*.*?\*/|--[^\n]*','',sql,flags=re.S).strip().rstrip(';').strip()
    if ';' in s: raise ValueError('Only one SQL statement is allowed')
    if not re.match(r'^(SELECT|WITH)\b',s,re.I): raise ValueError('Only SELECT/WITH queries allowed')
    if re.search(r'\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|ATTACH|DETACH|PRAGMA|VACUUM|GRANT|REVOKE)\b',s,re.I): raise ValueError('Read-only query blocked')
    return s
def run_readonly_query(url,sql):
    e=create_engine(_url(url),pool_pre_ping=True)
    try:
        with e.connect() as c:return pd.read_sql_query(text(validate_select_sql(sql)),c)
    finally:e.dispose()
