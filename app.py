import io, os, hashlib, time
from datetime import datetime
import pandas as pd
import streamlit as st
from streamlit_autorefresh import st_autorefresh
import plotly.express as px
from dotenv import load_dotenv
from nexus.data import load_upload, list_tables, load_table, run_readonly_query
from nexus.analysis import profile_dataframe, quick_insights, make_ai_context, deterministic_answer, semantic_columns
from nexus.ai import ask_ai

load_dotenv()
st.set_page_config(page_title='NEXUS AI | Intelligence Workspace',page_icon='🧠',layout='wide',initial_sidebar_state='expanded')
CSS='''<style>
:root{--bg:#071225;--panel:#101f38;--panel2:#142744;--blue:#4c8dff;--teal:#22d3b4;--purple:#a78bfa;--muted:#9aacc7;--white:#eef4ff}
.stApp{background:radial-gradient(ellipse at 12% 0%,#142d51 0%,#09172c 38%,#071225 78%);color:var(--white)}
[data-testid="stHeader"]{background:rgba(7,18,37,.85)} [data-testid="stSidebar"]{background:linear-gradient(180deg,#0b1930,#101f38);border-right:1px solid #243b5d}
.block-container{padding-top:1.3rem;max-width:1600px}.nexus-hero{padding:1.5rem 1.7rem;border:1px solid #29466d;border-radius:22px;background:linear-gradient(115deg,rgba(31,69,119,.8),rgba(18,36,67,.82) 55%,rgba(65,48,111,.55));box-shadow:0 18px 50px #02081766;margin-bottom:1.1rem}
.nexus-kicker{color:#80a9e8;font-size:.78rem;letter-spacing:.16em;text-transform:uppercase;font-weight:700}.nexus-title{font-size:2.15rem;font-weight:800;color:#f4f7ff;margin:.25rem 0}.nexus-sub{color:#b2c4df;font-size:1rem}.kpi{background:linear-gradient(145deg,#142945,#101e35);border:1px solid #29466a;border-radius:17px;padding:17px 19px;min-height:118px;box-shadow:0 10px 28px #02081755}.kpi-label{font-size:.78rem;color:#a8bbd7;text-transform:uppercase;letter-spacing:.08em}.kpi-value{font-size:1.8rem;font-weight:800;color:#f4f7ff;margin-top:8px}.kpi-foot{font-size:.75rem;color:#45d7bd;margin-top:3px}.section-head{font-size:1.15rem;font-weight:750;color:#edf4ff;margin:.4rem 0 .8rem}.dataset-card{padding:13px 15px;border-radius:14px;background:#12243e;border:1px solid #2a4569;margin:6px 0}.stButton>button{border-radius:10px;border:1px solid #3a5d8d;background:linear-gradient(100deg,#2466c7,#6549b6);color:white;font-weight:650}.stButton>button:hover{border-color:#55d5c0;color:white;box-shadow:0 0 0 2px #35cdb333}.stDownloadButton>button{background:#18365a!important;color:#f3f7ff!important;border:1px solid #42618a!important;border-radius:10px}.stTabs [data-baseweb="tab-list"]{gap:7px;background:#0e1d34;padding:7px;border-radius:13px}.stTabs [data-baseweb="tab"]{background:transparent;border-radius:9px;color:#b9cbe5}.stTabs [aria-selected="true"]{background:#1d3b65;color:white}.stMetric{background:#132641;border:1px solid #2a4569;padding:13px;border-radius:14px}.stMetric label{color:#a8bbd7}.stMetric [data-testid="stMetricValue"]{color:#f5f8ff}.stTextInput input,.stTextArea textarea,.stSelectbox>div>div,.stNumberInput input{background:#12243e!important;color:#edf4ff!important;border-color:#2b4669!important}.stDataFrame{border:1px solid #29466a;border-radius:12px;overflow:hidden}p,li,label{color:#d7e3f5} .muted{color:#9aacc7}.stAlert{border-radius:12px}

/* High-contrast controls and readable text across Streamlit/BaseWeb widgets */
html,body,[data-testid="stAppViewContainer"],.stApp{color:#eef4ff!important}
[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li,[data-testid="stMarkdownContainer"] span{color:#dce8f8}
label,[data-testid="stWidgetLabel"],.stCaption,small{color:#c1d0e5!important}
/* Streamlit BaseWeb select: force readable selected value; keep dropdown menu light */
.stSelectbox [data-baseweb="select"]>div,.stMultiSelect [data-baseweb="select"]>div{background:#142744!important;border:1px solid #42618a!important}
.stSelectbox [data-baseweb="select"] input,.stSelectbox [data-baseweb="select"] [data-testid],.stSelectbox [data-baseweb="select"] div,.stSelectbox [data-baseweb="select"] span,.stMultiSelect [data-baseweb="select"] *{color:#f1f6ff!important;-webkit-text-fill-color:#f1f6ff!important}
.stSelectbox [data-baseweb="select"] svg,.stMultiSelect [data-baseweb="select"] svg{fill:#dce8f8!important;color:#dce8f8!important}
[data-baseweb="popover"] [role="listbox"]{background:#f5f7fb!important}
[data-baseweb="popover"] [role="option"],[data-baseweb="popover"] [role="option"] *{color:#172338!important;-webkit-text-fill-color:#172338!important}
/* Plotly chart container and iframe surfaces */
[data-testid="stPlotlyChart"], [data-testid="stPlotlyChart"]>div{background:transparent!important}
[data-testid="stPlotlyChart"] iframe{background:transparent!important}
.stTextInput input,.stTextArea textarea,.stNumberInput input{color:#f1f6ff!important;background:#142744!important}
[data-testid="stJson"],.stJson pre,.stJson code{background:#132641!important;color:#eaf2ff!important;border:1px solid #345477!important;border-radius:12px}
[data-testid="stCode"] pre{background:#132641!important;color:#eaf2ff!important}
[data-testid="stDataFrame"]{color:#eaf2ff!important}
[data-testid="stMetricLabel"],[data-testid="stMetricValue"]{color:#f1f6ff!important}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3{color:#f1f6ff!important}
[data-testid="stRadio"] label{color:#eaf2ff!important}

/* NEXUS visibility repair: Streamlit 1.67 BaseWeb controls */
[data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stMultiSelect"] [data-baseweb="select"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div {
    background-color: #142744 !important;
    border-color: #5b7da8 !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] *,
[data-testid="stMultiSelect"] [data-baseweb="select"] * {
    color: #f8fbff !important;
    -webkit-text-fill-color: #f8fbff !important;
    opacity: 1 !important;
}
[data-testid="stSelectbox"] input,
[data-testid="stMultiSelect"] input {
    color: #f8fbff !important;
    -webkit-text-fill-color: #f8fbff !important;
    caret-color: #f8fbff !important;
}
[data-testid="stSelectbox"] svg,
[data-testid="stMultiSelect"] svg {
    fill: #e8f1ff !important;
    color: #e8f1ff !important;
}
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] *,
[data-testid="stSelectbox"] label,
[data-testid="stMultiSelect"] label {
    color: #eaf2ff !important;
}
/* Info/success/warning/error banners must match the dark theme */
[data-testid="stAlert"], .stAlert {
    background: #142744 !important;
    border: 1px solid #45658d !important;
    border-radius: 12px !important;
    color: #f1f6ff !important;
}
[data-testid="stAlert"] *,
.stAlert * {
    color: #f1f6ff !important;
    -webkit-text-fill-color: #f1f6ff !important;
    opacity: 1 !important;
}
[data-testid="stAlert"] svg,
.stAlert svg {
    fill: #8fc1ff !important;
    color: #8fc1ff !important;
}
/* Keep uploader and its labels consistent with the workspace theme */
[data-testid="stFileUploader"] section,
[data-testid="stFileUploader"] [data-testid="stFileUploaderDropzone"] {
    background: #142744 !important;
    border-color: #45658d !important;
}
[data-testid="stFileUploader"] * {
    color: #eaf2ff !important;
}


/* Power BI-inspired executive dashboard canvas */
.pbi-banner{display:flex;align-items:center;justify-content:space-between;gap:18px;padding:18px 24px;margin:4px 0 16px;border-radius:16px;background:linear-gradient(105deg,#102c50 0%,#183b68 52%,#332c67 100%);border:1px solid #315783;box-shadow:0 12px 32px #02081766}
.pbi-banner h1{font-size:1.75rem!important;line-height:1.2;margin:0!important;color:#f8fbff!important;letter-spacing:.01em}
.pbi-banner p{margin:5px 0 0!important;color:#bfd2ee!important;font-size:.9rem}
.pbi-tag{font-size:.72rem;font-weight:800;letter-spacing:.13em;color:#75e5d2;text-transform:uppercase}
.pbi-kpi{min-height:116px;padding:15px 16px;border-radius:13px;background:linear-gradient(145deg,#142d4b,#10223b);border:1px solid #2b4d72;border-top:3px solid #438dff;box-shadow:0 8px 22px #02081755}
.pbi-kpi.teal{border-top-color:#25c9b3}.pbi-kpi.purple{border-top-color:#a78bfa}.pbi-kpi.gold{border-top-color:#f5b94c}.pbi-kpi.rose{border-top-color:#fb7185}
.pbi-kpi-label{font-size:.72rem;letter-spacing:.09em;text-transform:uppercase;color:#b8cbe4;font-weight:750}
.pbi-kpi-value{font-size:1.75rem;line-height:1.2;font-weight:850;color:#fff;margin-top:12px;overflow-wrap:anywhere}
.pbi-kpi-note{font-size:.72rem;color:#83dfd1;margin-top:5px}
.pbi-panel{background:linear-gradient(160deg,#10233d,#0c1b30);border:1px solid #294665;border-radius:13px;padding:10px 12px 4px;margin-bottom:13px;box-shadow:0 8px 22px #02081744}
.pbi-panel-title{margin:-10px -12px 8px;padding:9px 12px;border-radius:12px 12px 0 0;background:linear-gradient(90deg,#235c9f,#315eaa 55%,#55469a);color:#fff;font-size:.87rem;font-weight:800;letter-spacing:.02em}
.pbi-filter-title{color:#dce9fb;font-size:.75rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;margin:2px 0 6px}
.pbi-foot{color:#91a9c8;font-size:.72rem;margin-top:5px}
[data-testid="stPlotlyChart"]{border:1px solid #294665;border-radius:12px;background:#0d1d32!important;padding:3px}
[data-testid="stPlotlyChart"] .js-plotly-plot{border-radius:10px}
[data-testid="stSelectbox"] label,[data-testid="stMultiSelect"] label{font-weight:750!important;letter-spacing:.02em}
@media(max-width:900px){.pbi-banner{align-items:flex-start;flex-direction:column}.pbi-banner h1{font-size:1.4rem!important}.pbi-kpi-value{font-size:1.35rem}}

</style>'''
st.markdown(CSS,unsafe_allow_html=True)
for k,v in {'datasets':{},'active_key':None,'db_url':'','db_tables':[],'ai_history':{},'nexus_page':'Overview'}.items():
    if k not in st.session_state:st.session_state[k]=v

def open_dataset_page(key):
    st.session_state.active_key=key
    st.session_state.nexus_page='Dataset dashboard'

def add_dataset(key,df,source='upload',meta=None):
    st.session_state.datasets[key]={'df':df.copy(),'source':source,'meta':meta or {},'loaded_at':datetime.now().strftime('%Y-%m-%d %H:%M:%S'),'version':hashlib.sha256(pd.util.hash_pandas_object(df,index=True).values.tobytes()).hexdigest()}
    st.session_state.active_key=key

def card(label,value,foot):
    st.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div><div class="kpi-foot">{foot}</div></div>',unsafe_allow_html=True)
def money(x):return f'{x:,.2f}'
def style_chart(fig):
    """Force every Plotly visualization to use the NEXUS dark BI palette."""
    fig.update_layout(
        template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='#101f38',
        font=dict(color='#eaf2ff',family='Inter, Segoe UI, sans-serif'),
        title=dict(font=dict(color='#f4f7ff',size=17)),
        legend=dict(font=dict(color='#dce8f8')),
        margin=dict(l=18,r=18,t=55,b=24),
        colorway=['#4c8dff','#22d3b4','#a78bfa','#f59e0b','#fb7185','#38bdf8']
    )
    fig.update_xaxes(showgrid=False,zerolinecolor='#345477',tickfont=dict(color='#dce8f8'),title_font=dict(color='#dce8f8'))
    fig.update_yaxes(gridcolor='#29415f',zerolinecolor='#345477',tickfont=dict(color='#dce8f8'),title_font=dict(color='#dce8f8'))
    return fig

with st.sidebar:
    st.markdown('## 🧠 NEXUS AI')
    st.caption('INTELLIGENCE WORKSPACE')
    page=st.radio('NAVIGATION',['Overview','Dataset dashboard','Ask NEXUS','Data quality','Forecast & reports','Database / SQL'],key='nexus_page',label_visibility='collapsed')
    st.divider();st.markdown('### + Add data')
    mode=st.radio('Source',['File upload','Database'],horizontal=True,label_visibility='collapsed')
    if mode=='File upload':
        files=st.file_uploader('Upload one or more datasets',type=['csv','xlsx','xls','json','parquet'],accept_multiple_files=True,label_visibility='collapsed')
        if files:
            for f in files:
                try:
                    for sheet,frame in load_upload(f).items():
                        key=f'{f.name} · {sheet}'
                        sig=hashlib.sha256(f.getvalue()+sheet.encode()).hexdigest()
                        if key not in st.session_state.datasets or st.session_state.datasets[key]['meta'].get('signature')!=sig:
                            add_dataset(key,frame,'upload',{'filename':f.name,'bytes':f.getvalue(),'sheet':sheet,'signature':sig})
                except Exception as e:st.error(f'{f.name}: {e}')
    else:
        url=st.text_input('SQLAlchemy URL',value=st.session_state.db_url,type='password',placeholder='sqlite:///C:/data/company.db')
        if st.button('Connect database',width="stretch"):
            try:st.session_state.db_url=url;st.session_state.db_tables=list_tables(url);st.success(f'{len(st.session_state.db_tables)} tables found')
            except Exception as e:st.error(str(e))
        if st.session_state.db_tables:
            table=st.selectbox('Table',st.session_state.db_tables)
            if st.button('Load table',width="stretch"):
                try:add_dataset(f'Database · {table}',load_table(st.session_state.db_url,table),'sql',{'table':table});st.success('Loaded')
                except Exception as e:st.error(str(e))
    st.divider();st.markdown('### Workspace')
    if st.session_state.datasets:
        for key,item in list(st.session_state.datasets.items()):
            st.markdown(f'<div class="dataset-card">📁 <b>{key[:31]}</b><br><small class="muted">{len(item["df"]):,} rows · {len(item["df"].columns)} columns</small></div>',unsafe_allow_html=True)
            c1,c2=st.columns(2)
            if c1.button('Open',key='open'+key,width="stretch"):st.session_state.active_key=key
            if c2.button('Remove',key='del'+key,width="stretch"):
                del st.session_state.datasets[key];st.session_state.ai_history.pop(key,None)
                if st.session_state.active_key==key:st.session_state.active_key=next(iter(st.session_state.datasets),None)
                st.rerun()
        if st.button('Clear entire workspace',width="stretch"):
            st.session_state.datasets={};st.session_state.active_key=None;st.session_state.ai_history={};st.rerun()
    else:st.caption('No datasets loaded yet.')
    st.divider();ai_mode=st.selectbox('AI provider',['auto','local','cloud'],help='Local uses your Ollama model. Cloud requires API settings in .env.')
    st.caption('Local-first · Ollama llama3.2 supported')

st.markdown('<div class="nexus-hero"><div class="nexus-kicker">Business intelligence · powered by data</div><div class="nexus-title">NEXUS AI Data Analyst</div><div class="nexus-sub">Turn raw datasets into decisions. Explore, understand, forecast and report — in one workspace.</div></div>',unsafe_allow_html=True)
if not st.session_state.datasets:
    st.markdown('### Your analytics workspace is ready')
    c=st.columns(3)
    for col,ico,title,desc in zip(c,['📊','🧠','📈'],['Interactive BI dashboards','AI-powered analysis','Executive reporting'],['KPIs, filters, charts and drill-downs.','Ask questions with deterministic calculations and local AI explanations.','Generate downloadable PDF and Excel reports.']):
        with col:st.markdown(f'<div class="kpi"><div style="font-size:1.7rem">{ico}</div><b>{title}</b><p class="muted">{desc}</p></div>',unsafe_allow_html=True)
    st.info('Upload CSV, Excel, JSON or Parquet files from the sidebar, or connect a SQL database.')
    st.stop()
keys=list(st.session_state.datasets)
if st.session_state.active_key not in keys:st.session_state.active_key=keys[0]
active=st.selectbox('ACTIVE DATASET',keys,index=keys.index(st.session_state.active_key));st.session_state.active_key=active
record=st.session_state.datasets[active];df=record['df'];sem=semantic_columns(df)
# Refresh controls. File upload is a browser snapshot; re-upload to replace changed file.
r1,r2,r3=st.columns([1,1,2])
with r1:
    if st.button('↻ Refresh dataset',width="stretch"):
        try:
            if record['source']=='sql':
                new=load_table(st.session_state.db_url,record['meta']['table']);add_dataset(active,new,'sql',record['meta']);st.success('Database data refreshed');st.rerun()
            else:st.info('For file uploads, re-select/re-upload the changed file to refresh its snapshot.')
        except Exception as e:st.error(str(e))
with r2:st.caption('Last loaded: '+record['loaded_at'])
with r3:st.caption(('SQL source · refresh supported' if record['source']=='sql' else 'File snapshot · re-upload changed source to refresh'))
if record['source']=='sql':
    refresh_choice=st.selectbox('Database auto-refresh',['Off','30 seconds','1 minute','5 minutes','15 minutes'],index=0)
    refresh_ms={'30 seconds':30000,'1 minute':60000,'5 minutes':300000,'15 minutes':900000}.get(refresh_choice)
    if refresh_ms:
        st_autorefresh(interval=refresh_ms,key='nexus_sql_refresh_'+active)
        try:
            refreshed=load_table(st.session_state.db_url,record['meta']['table'])
            refreshed_sig=hashlib.sha256(pd.util.hash_pandas_object(refreshed,index=True).values.tobytes()).hexdigest()
            if refreshed_sig!=record['version']:
                add_dataset(active,refreshed,'sql',record['meta']);record=st.session_state.datasets[active];df=record['df'];st.toast('Database changes detected — dashboard refreshed')
        except Exception as e:st.warning(f'Auto-refresh failed: {e}')
if df.empty:st.warning('Selected dataset has no rows.');st.stop()

if page=='Overview':
    st.markdown('<div class="section-head">🏠 Workspace overview</div>',unsafe_allow_html=True)
    total_rows=sum(len(x['df']) for x in st.session_state.datasets.values())
    total_cols=sum(len(x['df'].columns) for x in st.session_state.datasets.values())
    total_missing=sum(int(x['df'].isna().sum().sum()) for x in st.session_state.datasets.values())
    o1,o2,o3,o4=st.columns(4)
    with o1: card('Datasets',f'{len(st.session_state.datasets):,}','Separate data workspaces')
    with o2: card('Total records',f'{total_rows:,}','Across loaded datasets')
    with o3: card('Total fields',f'{total_cols:,}','Across loaded datasets')
    with o4: card('Missing cells',f'{total_missing:,}','Across loaded datasets')
    st.markdown('<div class="section-head">📁 Your datasets</div>',unsafe_allow_html=True)
    for dataset_name, dataset_item in st.session_state.datasets.items():
        dfa=dataset_item['df']; dleft,dright=st.columns([4,1])
        with dleft:
            st.markdown(f'<div class="dataset-card"><b>{dataset_name}</b><br><span class="muted">{len(dfa):,} rows · {len(dfa.columns)} columns · {dataset_item["source"].upper()} source</span></div>',unsafe_allow_html=True)
        with dright:
            st.button('Open dashboard',key='overview_open_'+dataset_name,width="stretch",on_click=open_dataset_page,args=(dataset_name,))
    st.info('Choose “Dataset dashboard” in the left navigation to explore the currently selected dataset. Each dataset has its own isolated analysis context.')
elif page=='Dataset dashboard':
    # Power BI-inspired report canvas: KPI strip, slicers, and a two-row visual grid.
    numeric=df.select_dtypes(include='number').columns.tolist()
    sem=semantic_columns(df)
    catcols=[c for c in df.columns if c not in numeric and df[c].nunique(dropna=True)<=250]
    datecols=[c for c in df.columns if pd.api.types.is_datetime64_any_dtype(df[c]) or any(w in str(c).lower() for w in ['date','time','timestamp'])]
    default_metric=sem['revenue'] if sem['revenue'] in numeric else (numeric[0] if numeric else None)
    default_category=sem['category'] if sem['category'] in catcols else (catcols[0] if catcols else None)
    default_product=sem['product'] if sem['product'] in catcols else None
    # Filters are kept local to this report view and never mutate the source dataset.
    with st.container():
        st.markdown(f'<div class="pbi-banner"><div><div class="pbi-tag">NEXUS AI · BUSINESS INTELLIGENCE</div><h1>{active.split(" · ")[0]} — ANALYTICS DASHBOARD</h1><p>Interactive report · dataset-specific KPIs, slicers and visual analysis</p></div><div class="pbi-tag">LIVE WORKSPACE</div></div>',unsafe_allow_html=True)
    report_col, filter_col=st.columns([4.2,1.0],gap='large')
    with filter_col:
        st.markdown('<div class="pbi-panel-title">REPORT FILTERS</div>',unsafe_allow_html=True)
        st.markdown('<div class="pbi-filter-title">Category</div>',unsafe_allow_html=True)
        cat_filter=None
        if default_category:
            vals=sorted(df[default_category].dropna().astype(str).unique().tolist())
            cat_filter=st.multiselect('Category',vals,default=[],placeholder='All categories',label_visibility='collapsed',key='pbi_cat_'+str(active))
        else:
            st.caption('No category-like field detected.')
        st.markdown('<div class="pbi-filter-title">Product / segment</div>',unsafe_allow_html=True)
        product_filter=None
        if default_product and default_product!=default_category:
            vals=sorted(df[default_product].dropna().astype(str).unique().tolist())
            product_filter=st.multiselect('Product',vals,default=[],placeholder='All products',label_visibility='collapsed',key='pbi_prod_'+str(active))
        elif catcols:
            alt=next((c for c in catcols if c!=default_category),None)
            if alt:
                vals=sorted(df[alt].dropna().astype(str).unique().tolist())
                product_filter=st.multiselect(alt,vals,default=[],placeholder='All values',label_visibility='collapsed',key='pbi_alt_'+str(active))
        st.markdown('<div class="pbi-filter-title">Primary measure</div>',unsafe_allow_html=True)
        metric=st.selectbox('Primary measure',numeric,index=numeric.index(default_metric) if default_metric else 0,label_visibility='collapsed',key='pbi_metric_'+str(active)) if numeric else None
        st.markdown('<div class="pbi-filter-title">Break down by</div>',unsafe_allow_html=True)
        group_options=[c for c in catcols]
        group=st.selectbox('Break down by',group_options,index=group_options.index(default_category) if default_category in group_options else 0,label_visibility='collapsed',key='pbi_group_'+str(active)) if group_options else None
        if datecols:
            st.markdown('<div class="pbi-filter-title">Date field</div>',unsafe_allow_html=True)
            date_col=st.selectbox('Date field',datecols,label_visibility='collapsed',key='pbi_date_'+str(active))
        else: date_col=None
        st.markdown('<div class="pbi-foot">Choose one or more values to filter the report. Empty selections mean All.</div>',unsafe_allow_html=True)
    dash=df.copy()
    if default_category and cat_filter:
        dash=dash[dash[default_category].astype(str).isin(cat_filter)]
    if default_product and default_product!=default_category and product_filter:
        dash=dash[dash[default_product].astype(str).isin(product_filter)]
    elif product_filter and catcols:
        alt=next((c for c in catcols if c!=default_category),None)
        if alt: dash=dash[dash[alt].astype(str).isin(product_filter)]
    with report_col:
        st.markdown('<div class="pbi-tag" style="margin:0 0 8px">EXECUTIVE SUMMARY</div>',unsafe_allow_html=True)
        prof=profile_dataframe(dash)
        # Select meaningful numeric KPI candidates without assuming a particular dataset schema.
        kpi_specs=[]
        if metric:
            kpi_specs.append((f'TOTAL {metric}',f'{dash[metric].sum():,.2f}','Filtered total','blue'))
            kpi_specs.append((f'AVERAGE {metric}',f'{dash[metric].mean():,.2f}' if dash[metric].notna().any() else '—','Mean per record','teal'))
        if sem['quantity'] in numeric and sem['quantity']!=metric:
            kpi_specs.append(('TOTAL QUANTITY',f'{dash[sem["quantity"]].sum():,.0f}','Units / quantity','purple'))
        kpi_specs.append(('TOTAL RECORDS',f'{len(dash):,}','Rows after filters','gold'))
        kpi_specs.append(('DATA QUALITY GAPS',f'{int(dash.isna().sum().sum()):,}',f'{int(dash.duplicated().sum()):,} duplicate rows','rose'))
        kpi_specs=kpi_specs[:5]
        cols=st.columns(len(kpi_specs),gap='small')
        for i,(label,value,note,accent) in enumerate(kpi_specs):
            with cols[i]: st.markdown(f'<div class="pbi-kpi {accent}"><div class="pbi-kpi-label">{label}</div><div class="pbi-kpi-value">{value}</div><div class="pbi-kpi-note">{note}</div></div>',unsafe_allow_html=True)
        if dash.empty:
            st.warning('No rows match the selected filters. Clear one or more slicers to view the dashboard.')
        else:
            # Top visual row: category performance, distribution, and measure relationship.
            left,mid,right=st.columns([1.25,1.15,1.25],gap='small')
            if metric and group:
                grouped=dash.groupby(group,dropna=False)[metric].sum().sort_values(ascending=False).head(12).reset_index()
                with left:
                    st.markdown('<div class="pbi-panel-title">'+str(metric)+' BY '+str(group).upper()+'</div>',unsafe_allow_html=True)
                    fig=px.bar(grouped,x=group,y=metric,color=metric,color_continuous_scale=['#245b9d','#27c7b2'],template='plotly_dark')
                    fig.update_layout(showlegend=False,coloraxis_showscale=False,xaxis_title='',yaxis_title=metric,margin=dict(l=8,r=8,t=12,b=55),height=285)
                    fig.update_xaxes(tickangle=-35,tickfont=dict(size=10));st.plotly_chart(style_chart(fig),width='stretch',config={'displayModeBar':False})
                with mid:
                    st.markdown('<div class="pbi-panel-title">CATEGORY CONTRIBUTION</div>',unsafe_allow_html=True)
                    pie=px.pie(grouped.head(8),names=group,values=metric,hole=.58,template='plotly_dark',color_discrete_sequence=['#3b82f6','#20c7b2','#8b78e6','#f5b94c','#fb7185','#38bdf8','#a3e635','#f97316'])
                    pie.update_traces(textposition='outside',textinfo='percent',hole=.58);pie.update_layout(showlegend=True,legend=dict(font=dict(size=9)),margin=dict(l=4,r=4,t=12,b=8),height=285)
                    st.plotly_chart(style_chart(pie),width='stretch',config={'displayModeBar':False})
            else:
                with left: st.info('Choose a numeric measure and a category-like field to build the category visuals.')
                with mid: st.info('A category field is needed for contribution analysis.')
            with right:
                st.markdown('<div class="pbi-panel-title">NUMERIC DISTRIBUTION</div>',unsafe_allow_html=True)
                if metric:
                    hist=px.histogram(dash,x=metric,nbins=24,template='plotly_dark',color_discrete_sequence=['#3b82f6'])
                    hist.update_layout(xaxis_title=metric,yaxis_title='Record count',margin=dict(l=8,r=8,t=12,b=35),height=285)
                    st.plotly_chart(style_chart(hist),width='stretch',config={'displayModeBar':False})
                else: st.caption('No numeric measure available.')
            # Bottom row: trend and top records / ranking.
            bottom_left,bottom_right=st.columns([1.25,1.15],gap='small')
            with bottom_left:
                st.markdown('<div class="pbi-panel-title">TREND OVER TIME</div>',unsafe_allow_html=True)
                if date_col and metric:
                    tmp=dash[[date_col,metric]].copy();tmp[date_col]=pd.to_datetime(tmp[date_col],errors='coerce');tmp=tmp.dropna().set_index(date_col).resample('ME')[metric].sum().reset_index()
                    if not tmp.empty:
                        line=px.area(tmp,x=date_col,y=metric,template='plotly_dark',color_discrete_sequence=['#22c7b4'])
                        line.update_traces(line=dict(width=2),fill='tozeroy',fillcolor='rgba(34,199,180,.14)');line.update_layout(margin=dict(l=8,r=8,t=12,b=35),height=300,xaxis_title='',yaxis_title=metric)
                        st.plotly_chart(style_chart(line),width='stretch',config={'displayModeBar':False})
                    else: st.info('No valid dates available for the selected filter.')
                else: st.info('A date/time field and numeric measure are needed for trend analysis.')
            with bottom_right:
                st.markdown('<div class="pbi-panel-title">TOP 10 RECORDS BY '+(str(metric).upper() if metric else 'ROW COUNT')+'</div>',unsafe_allow_html=True)
                if metric:
                    top=dash.nlargest(10,metric).copy()
                    label_col=sem['product'] if sem['product'] in top.columns else (group if group in top.columns else None)
                    if label_col:
                        top_plot=top[[label_col,metric]].copy();top_plot[label_col]=top_plot[label_col].astype(str).str.slice(0,34)
                        bar=px.bar(top_plot.sort_values(metric),x=metric,y=label_col,orientation='h',template='plotly_dark',color=metric,color_continuous_scale=['#285da1','#22c7b4'])
                        bar.update_layout(showlegend=False,coloraxis_showscale=False,margin=dict(l=8,r=8,t=12,b=30),height=300,xaxis_title=metric,yaxis_title='')
                        st.plotly_chart(style_chart(bar),width='stretch',config={'displayModeBar':False})
                    else:
                        st.dataframe(top,width='stretch',height=300)
                else: st.dataframe(dash.head(10),width='stretch',height=300)
        with st.expander('Dataset preview · filtered rows',expanded=False): st.dataframe(dash.head(1000),width='stretch')
        st.download_button('⬇ Download filtered dataset as CSV',dash.to_csv(index=False).encode('utf-8'),file_name='nexus_filtered_dataset.csv',mime='text/csv')
elif page=='Ask NEXUS':
    st.markdown('<div class="section-head">💬 Ask NEXUS</div>',unsafe_allow_html=True)
    st.caption('Answers are scoped to the currently selected dataset. Numeric results are calculated with Pandas before AI explanation.')
    q=st.text_area('Your question',placeholder='Which product has the highest sales? What is total revenue? Show missing values…',height=100)
    if st.button('Analyze question',type='primary'):
        if not q.strip():st.warning('Enter a question first.')
        else:
            result=deterministic_answer(df,q)
            if result:
                st.markdown('#### Verified calculation');st.markdown(result)
                try:
                    explanation,provider=ask_ai(make_ai_context(df,q,result),ai_mode);st.caption(f'Explanation by {provider}');st.markdown(explanation)
                except Exception:st.caption('Deterministic Pandas result shown; AI explanation unavailable or not configured.')
            else:
                try:
                    answer,provider=ask_ai(make_ai_context(df,q),ai_mode);st.caption(f'Answered by {provider} · based on dataset profile and summaries');st.markdown(answer)
                except Exception as e:st.error(str(e));st.info('Try a specific question about totals, averages, top products, maximums, missing values or duplicates.')
elif page=='Data quality':
    st.markdown('<div class="section-head">🧹 Data quality & profiling</div>',unsafe_allow_html=True)
    a,b,c=st.columns(3);a.metric('Missing cells',f'{df.isna().sum().sum():,}');b.metric('Duplicate rows',f'{df.duplicated().sum():,}');c.metric('Memory estimate',f'{df.memory_usage(deep=True).sum()/1024/1024:.1f} MB')
    prof=pd.DataFrame({'Column':df.columns.astype(str),'Type':df.dtypes.astype(str).values,'Missing':df.isna().sum().values,'Missing %':(df.isna().mean()*100).round(2).values,'Unique':df.nunique(dropna=True).values})
    st.dataframe(prof,width="stretch")
    st.subheader('Numeric distribution');nums=df.select_dtypes(include='number').columns.tolist()
    if nums:
        col=st.selectbox('Numeric column',nums);s=df[col].dropna();q1=s.quantile(.25);q3=s.quantile(.75);iqr=q3-q1;out=((s<q1-1.5*iqr)|(s>q3+1.5*iqr)).sum();st.write(f'Outlier candidates by 1.5×IQR: **{out:,}**');st.plotly_chart(style_chart(px.histogram(df,x=col,marginal='box',template='plotly_dark')),width="stretch")
    for x in quick_insights(df):st.write('• '+x)
elif page=='Forecast & reports':
    st.markdown('<div class="section-head">📈 Forecast & executive reports</div>',unsafe_allow_html=True)
    nums=df.select_dtypes(include='number').columns.tolist();dates=[c for c in df.columns if 'date' in str(c).lower() or 'time' in str(c).lower()]
    if nums and dates:
        dc=st.selectbox('Date column',dates);mc=st.selectbox('Measure',nums);period=st.selectbox('Forecast horizon (periods)',[3,6,12]);tmp=df[[dc,mc]].copy();tmp[dc]=pd.to_datetime(tmp[dc],errors='coerce');tmp=tmp.dropna().set_index(dc).resample('ME')[mc].sum().reset_index()
        if len(tmp)>=3:
            import numpy as np
            x=np.arange(len(tmp));coef=np.polyfit(x,tmp[mc].values,1);future_x=np.arange(len(tmp),len(tmp)+period);freq='ME';future_dates=pd.date_range(tmp[dc].max()+pd.offsets.MonthEnd(1),periods=period,freq=freq);pred=np.polyval(coef,future_x)
            forecast=pd.DataFrame({dc:future_dates,mc:pred,'Type':'Forecast'});hist=tmp.copy();hist['Type']='Actual';combined=pd.concat([hist,forecast],ignore_index=True)
            st.plotly_chart(style_chart(px.line(combined,x=dc,y=mc,color='Type',markers=True,title='Baseline linear trend forecast',template='plotly_dark')),width="stretch");st.dataframe(forecast,width="stretch");st.caption('Forecast is a simple linear trend baseline, not a causal or seasonality-aware prediction. Treat as directional.')
        else:st.info('At least three dated periods are required for baseline forecast.')
    else:st.info('Forecast requires a date/time column and at least one numeric measure.')
    st.subheader('Generate report')
    summary={'Dataset':active,'Generated':datetime.now().strftime('%Y-%m-%d %H:%M'),'Rows':len(df),'Columns':len(df.columns),'Missing cells':int(df.isna().sum().sum()),'Duplicates':int(df.duplicated().sum())}
    st.json(summary)
    output=io.BytesIO()
    with pd.ExcelWriter(output,engine='openpyxl') as writer:
        pd.DataFrame([summary]).to_excel(writer,index=False,sheet_name='Executive Summary');df.to_excel(writer,index=False,sheet_name='Data Preview' if len(df)<=1048575 else 'Data Preview')
        prof=pd.DataFrame({'Column':df.columns.astype(str),'Type':df.dtypes.astype(str).values,'Missing':df.isna().sum().values,'Unique':df.nunique().values});prof.to_excel(writer,index=False,sheet_name='Data Quality')
    st.download_button('⬇ Download Excel report',output.getvalue(),file_name='NEXUS_Executive_Report.xlsx',mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
        from reportlab.lib import colors
        from reportlab.lib.styles import getSampleStyleSheet
        pdf=io.BytesIO();doc=SimpleDocTemplate(pdf,pagesize=A4);styles=getSampleStyleSheet();story=[Paragraph('NEXUS AI — Executive Data Report',styles['Title']),Paragraph(active,styles['Heading2']),Spacer(1,12)]
        story.append(Table([['Metric','Value']]+[[k,str(v)] for k,v in summary.items()],style=TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#17365D')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('GRID',(0,0),(-1,-1),.4,colors.grey),('PADDING',(0,0),(-1,-1),7)])))
        story.append(Spacer(1,16));story.append(Paragraph('Key findings',styles['Heading2']))
        for item in quick_insights(df)[:10]:story.append(Paragraph(item.replace('&','&amp;'),styles['BodyText']));story.append(Spacer(1,6))
        doc.build(story);st.download_button('⬇ Download PDF report',pdf.getvalue(),file_name='NEXUS_Executive_Report.pdf',mime='application/pdf')
    except Exception as e:st.warning(f'PDF report module unavailable: {e}')
elif page=='Database / SQL':
    st.markdown('<div class="section-head">🗄️ Database explorer & read-only SQL</div>',unsafe_allow_html=True)
    st.warning('Use a database account with SELECT-only permissions. Query validation is an additional safeguard, not a substitute for database permissions.')
    if st.session_state.db_url:
        if st.button('Refresh table list'):
            try:st.session_state.db_tables=list_tables(st.session_state.db_url);st.success('Table list refreshed')
            except Exception as e:st.error(str(e))
        st.write('Tables:',', '.join(st.session_state.db_tables))
        sql=st.text_area('Read-only SQL query',value='SELECT 1',height=130)
        if st.button('Run query'):
            try:result=run_readonly_query(st.session_state.db_url,sql);st.dataframe(result,width="stretch");st.caption(f'{len(result):,} rows returned')
            except Exception as e:st.error(str(e))
    else:st.info('Connect a database from the sidebar first.')
st.divider();st.caption('NEXUS AI · Local-first analytics workspace · Dashboard and calculations are scoped to the selected dataset.')
