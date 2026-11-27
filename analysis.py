import pandas as pd
import numpy as np

def profile_dataframe(df):
    return {'rows':len(df),'columns':len(df.columns),'missing':int(df.isna().sum().sum()),'duplicates':int(df.duplicated().sum()),'numeric':len(df.select_dtypes(include='number').columns)}
def quick_insights(df):
    out=[]
    for c in df.select_dtypes(include='number').columns[:8]:
        s=df[c].dropna()
        if len(s): out.append(f'{c}: total {s.sum():,.2f}, average {s.mean():,.2f}, median {s.median():,.2f}.')
    out.append(f'{len(df):,} rows and {len(df.columns):,} columns; {int(df.isna().sum().sum()):,} missing cells and {int(df.duplicated().sum()):,} duplicate rows.')
    return out
def semantic_columns(df):
    cols=list(df.columns); lower={str(c).lower():c for c in cols}
    def find(words):
        for w in words:
            for k,c in lower.items():
                if w in k:return c
        return None
    return {'date':find(['date','time','created','timestamp']),'product':find(['product','item','sku','description','name']),'quantity':find(['quantity','qty','units','volume']),'revenue':find(['revenue','sales','amount','total','price','value']),'category':find(['category','segment','type','department']),'customer':find(['customer','client','buyer'])}
def deterministic_answer(df,question):
    q=question.lower(); nums=df.select_dtypes(include='number').columns.tolist(); sem=semantic_columns(df)
    if any(x in q for x in ['most selling','best selling','top selling','highest selling','top product','best product']) or ('product' in q and any(x in q for x in ['highest','top','most'])):
        group=sem['product'] or next((c for c in df.columns if df[c].dtype=='object' and df[c].nunique()<max(500,len(df)*.5)),None)
        metric=sem['quantity'] if (any(x in q for x in ['quantity','units','qty','most selling','best selling','top selling','highest selling']) and sem['quantity']) else sem['revenue']
        if metric and metric==group: metric=None
        if group:
            if metric:
                g=df.groupby(group,dropna=False)[metric].sum().sort_values(ascending=False).head(10)
                return f"Top item by total {metric}: **{g.index[0]}** ({g.iloc[0]:,.2f}).\n\nTop 10:\n"+g.to_string()+f"\n\nMethod: grouped `{metric}` by `{group}` and summed."
            counts=df[group].value_counts(dropna=False).head(10)
            return f"Most frequent product/category: **{counts.index[0]}** ({counts.iloc[0]:,} records).\n\nTop 10:\n"+counts.to_string()+f"\n\nMethod: record count by `{group}`. No quantity/revenue field was confidently identified."
    if any(x in q for x in ['how many rows','row count','number of records','total records']):return f'The dataset contains **{len(df):,} rows**.'
    if 'missing' in q or 'null' in q:return f"There are **{int(df.isna().sum().sum()):,} missing cells**. By column:\n"+df.isna().sum().sort_values(ascending=False).head(20).to_string()
    if 'duplicate' in q:return f"There are **{int(df.duplicated().sum()):,} exact duplicate rows**."
    if any(x in q for x in ['average','mean']) and nums:
        c=next((x for x in nums if x.lower() in q),nums[0]);return f"Average `{c}` = **{df[c].mean():,.2f}** (non-null rows: {df[c].count():,})."
    if any(x in q for x in ['total','sum','revenue','sales']) and nums:
        c=next((x for x in nums if x.lower() in q),sem['revenue'] or nums[0]);return f"Total `{c}` = **{df[c].sum():,.2f}** across {df[c].count():,} non-null values."
    if any(x in q for x in ['highest','maximum','max']) and nums:
        c=next((x for x in nums if x.lower() in q),nums[0]);idx=df[c].idxmax();return f"Maximum `{c}` = **{df.loc[idx,c]:,.2f}** at row index {idx}.\n\nFull matching row:\n\n"+df.loc[[idx]].to_string(index=False)
    if any(x in q for x in ['lowest','minimum','minimum','min']) and nums:
        c=next((x for x in nums if x.lower() in q),nums[0]);idx=df[c].idxmin();return f"Minimum `{c}` = **{df.loc[idx,c]:,.2f}** at row index {idx}.\n\n"+df.loc[[idx]].to_string(index=False)
    return None
def make_ai_context(df,question,result=None):
    numeric=df.describe(include='number').round(3).to_string() if len(df.select_dtypes(include='number').columns) else 'No numeric columns'
    cats={str(c):df[c].value_counts(dropna=False).head(8).to_dict() for c in df.select_dtypes(exclude='number').columns[:8]}
    return f"Question: {question}\nRows: {len(df)}; columns: {list(map(str,df.columns))}\nNumeric summary:\n{numeric}\nTop categorical values: {cats}\nDeterministic result (if any): {result}\nDo not invent data. If the question cannot be answered from this context, say what column/data is needed."
