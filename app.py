import io, os, zipfile
from pathlib import Path
import streamlit as st
import plotly.graph_objects as go
import statsmodels.api as sm
import requests
from analytics import *
from pipeline import load,FILE

st.set_page_config(page_title='RiskLens • India',layout='wide')
st.markdown("""<style>
.stApp{background:#f4f7fa;color:#152d42}
[data-testid=stMetric]{background:white;padding:15px;border-radius:13px;border:1px solid #dde6ed}
h1,h2,h3{letter-spacing:-.04em}
</style>""",unsafe_allow_html=True)
# The same offline importer runs in the hosted page and in this local view.
# Its only input is our bundled HTML. User files stay inside the browser.
if st.sidebar.toggle('Upload dataset', key='import_mode'):
    st.sidebar.caption('Turn this off to return to the Python economic models. Switching views clears the local file.')
    page = (FILE.parents[1] / 'RiskLens.html').read_text(encoding='utf-8')
    st.iframe(page.replace("if(location.hash==='#upload')show()", "show()"), height=960, alt='RiskLens dataset analysis')
    st.stop()

df=load()
x,z,log=st.cache_data(signals)(df)
last=log.iloc[-1]
driver=(z.iloc[-1]*[1,1,-1,1,1]).idxmax()
actions=dict(CPI='Review customer price sensitivity.',WPI='Check supplier quotes and input margins.',Industry='Review inventory against open orders.',USDINR='Review unhedged dollar invoices.',CallRate='Stress-test short-term funding costs.')
summary=f"Pressure is {last.Pressure.lower()}. "
if last.Pressure!='Low':
    summary+=f"{driver} leads the adverse moves ({z[driver].iloc[-1]:+.2f} standard deviations). {actions[driver]} "
summary+=f"{last['Largest deviation']} has the largest absolute deviation. {last['Forest votes']}/3 anomaly models flagged this month."
with st.sidebar:
    st.title('◈ RiskLens')
    st.caption('INDIA  /  ECONOMIC INTELLIGENCE')
    key=st.selectbox('Indicator',df.columns)
    n=st.select_slider('History in months',[24,36,60,120],value=60)
    st.divider()
    st.write('**Historical snapshot**')
    st.caption(f"{df.index[0]:%b %Y} – {df.index[-1]:%b %Y} · FRED")
    st.download_button('Download data',FILE.read_bytes(),'monthly.csv')
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as archive:
        for name in ['app.py','server.py','test_server.py','.gitignore','analytics.py','pipeline.py','test_project.py','requirements.txt','requirements-analytics.txt','index.py','.python-version','.vercelignore','README.md','data/monthly.csv','RiskLens.html']:
            path=FILE.parents[1]/name
            if path.exists(): archive.write(path,'RiskLens/'+name)
    st.download_button('Download project',buf.getvalue(),'RiskLens.zip')
st.caption(f"INDIA   /   MONTHLY REVIEW   •   {df.index[-1]:%B %Y}".upper())
st.title('Business risk monitor')
st.info(summary+' An anomaly alone does not confirm a business loss.')
for col,k in zip(st.columns(5),df):
    unit=' pp' if k=='CallRate' else '%'
    col.metric(k,f'{df[k].iloc[-1]:.2f}',f'{x[k].iloc[-1]:+.2f}{unit} YoY',delta_color='normal' if k=='Industry' else 'inverse')
st.caption('CPI, WPI and industry are indices. USDINR is rupees per dollar. Call rate is annualized percent. Changes compare with one year earlier.')
trend,risk,stats,brief=st.tabs(['Outlook','Risk signals','Statistics','Executive brief'])
best,f,table,p,alpha=st.cache_data(forecast)(df[key])
with trend:
    st.subheader(key+'  ·  Six-month outlook')
    fig=go.Figure()
    for s,label,color,dash in [(df[key].tail(n),'Recorded','#086e72','solid'),(pd.concat([df[key].tail(1),f]),best+' forecast','#e17930','dash')]:
        fig.add_scatter(x=s.index,y=s,name=label,mode='lines+markers',marker_size=4,line=dict(color=color,width=3,dash=dash))
    fig.update_layout(height=340,margin=dict(l=10,r=15,t=5,b=5),hovermode='x unified',legend_orientation='h',paper_bgcolor='white',plot_bgcolor='white',yaxis_gridcolor='#eaf0f4')
    st.plotly_chart(fig)
    st.caption(f'Historical projection from {df.index[-1]:%B %Y}. Lowest validation MAE selects {best}. Test scores cover 12 rolling one-month predictions.')
    st.dataframe(table.round(3))
    st.caption(f'Ridge α = {alpha:.3f} · Ljung–Box residual test, lag 3, p = {p:.3f}. Small sample limits detection of serial dependence.')
with risk:
    st.subheader('Last 12 months')
    st.dataframe(log.sort_index(ascending=False).round(2))
    st.caption('Pressure rises at 1 and 2 standard deviations above the prior 60-month mean of annual changes (below for industry). Unusual means |z| ≥ 3 or at least two forest votes. These are screening rules.')
    st.write('**Annual change · standardized deviation**')
    st.line_chart(z.tail(n))
    st.write('**Rolling 12-month volatility of annual changes**')
    st.line_chart(x[key].rolling(12).std().tail(n))
with stats:
    st.write('**Annual changes · descriptive statistics and correlations**')
    st.dataframe(x.describe().T.round(2))
    st.dataframe(x.corr().round(2))
    model=sm.OLS(x[key],sm.add_constant(x.drop(columns=key))).fit(cov_type='HAC',cov_kwds={'maxlags':12})
    st.write(f'**{key} · contemporaneous regression**  R² {model.rsquared:.3f}')
    st.dataframe(pd.DataFrame({'Coefficient':model.params,'HAC standard error':model.bse,'p (zero coefficient)':model.pvalues}).round(5))
    st.caption('Exploratory associations over the full sample. Robust errors allow for serial correlation. These estimates do not establish causality.')
with brief:
    st.subheader('Management review')
    report=summary+f' {best} projects {key} at {f.iloc[-1]:.2f} in {f.index[-1]:%B %Y}. One-month test MAE was {table.loc[best,"MAE"]:.2f}.'
    st.write(report)
    st.download_button('Save brief',report,'brief.txt')
    token=os.getenv('GEMINI_API_KEY')
    st.caption('Optional Gemini analysis sends only the brief above to Google. Set GEMINI_API_KEY before launch to enable.')
    if st.button('Generate with Gemini',disabled=not token):
        try:
            prompt='Using only this historical report, summarize signals and suggest one conditional check. No invented figures, causes, or confirmed losses. Distinguish projections from observations. '+report
            r=requests.post('https://generativelanguage.googleapis.com/v1beta/models/'+os.getenv('GEMINI_MODEL','gemini-3.1-flash-lite')+':generateContent',headers={'x-goog-api-key':token},json={'contents':[{'parts':[{'text':prompt}]}]},timeout=35,allow_redirects=False)
            r.raise_for_status()
            parts=r.json()['candidates'][0]['content']['parts']
            answer='\n'.join(p['text'] for p in parts if p.get('text') and not p.get('thought')).strip()
            if answer and token not in answer:
                st.text(answer)
                st.download_button('Save brief with commentary',report+'\n\nGemini commentary\n'+answer,'RiskLens-Gemini.txt')
            else:
                st.warning('Gemini returned no usable text. The local report remains available.')
        except (requests.RequestException,KeyError,IndexError):
            st.warning('Gemini unavailable. Check model access and quota. The local report remains available.')
