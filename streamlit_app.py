import os
from standalone.demo import DemoEngine
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title='ScoutIQ | Football intelligence',page_icon='⚽',layout='wide')
@st.cache_resource
def get_engine(): return DemoEngine()
st.markdown('''<style>.block-container{padding-top:2rem;max-width:1450px} [data-testid="stMetric"]{background:#142333;border:1px solid #26394a;border-radius:12px;padding:16px} [data-testid="stMetricValue"]{color:#55e2a0} h1,h2,h3{letter-spacing:-.035em} .eyebrow{color:#55e2a0;font-size:.78rem;font-weight:700;letter-spacing:.18em} </style>''',unsafe_allow_html=True)
def api(path,method='GET',**kw):
    try: return get_engine().dispatch(path,method,**kw)
    except ValueError as e:
        st.error(str(e));st.stop()
@st.cache_data(ttl=300)
def initial():return api('/metadata'),pd.DataFrame(api('/players'))
meta,players=initial(); positions=list(meta['features']); leagues=meta['leagues']
labels=dict(zip(players.profile_id,players.display_name+' · '+players.team+' · '+players.position_group))
def choose(label,df=players,key=None,default=None):
    ids=df.profile_id.tolist(); idx=next((i for i,v in enumerate(ids) if default and labels[v].startswith(default+' ·')),0)
    return st.selectbox(label,ids,index=idx,format_func=lambda x:labels[x],key=key)
def table(data,cols=None):
    d=pd.DataFrame(data)
    if d.empty:st.info('No matching profiles.');return d
    st.dataframe(d[cols] if cols else d,hide_index=True,use_container_width=True);return d

def download(d,name):st.download_button('Download CSV',d.to_csv(index=False),name,'text/csv')
def nice(f):return f.replace('_per90',' / 90').replace('_',' ').title()
base=['display_name','team','league','position_group','minutes_played']
with st.sidebar:
    st.markdown('## ⚽ SCOUTIQ')
    st.caption('RECRUITMENT INTELLIGENCE / DEMO')
    page=st.radio('Workspace',['Overview','Player explorer','Similarity engine','Player comparison','Smart recruitment','Playing styles','Model evaluation','Scouting reports','About'],label_visibility='collapsed')
    st.divider();st.caption('Fictional demonstration data · read-only');st.caption('Not a live transfer database. Scores are not transfer success probabilities.')
st.markdown('<div class="eyebrow">SCOUTIQ / PUBLIC DEMO / FICTIONAL DATA</div>',unsafe_allow_html=True)
st.title(page)
st.caption('Public read-only demo · All displayed player records are fictional.')
if page=='Overview':
    st.write('Explore statistically similar fictional players and customizable recruitment rankings.')
    for c,(label,value) in zip(st.columns(4),[('Demo leagues',len(leagues)),('Fictional clubs',players.team.nunique()),('Demo profiles',len(players)),('Position groups',len(positions))]):c.metric(label,f'{value:,}')
    a,b=st.columns(2)
    a.plotly_chart(px.bar(players.position_group.value_counts().rename_axis('Position').reset_index(name='Profiles'),x='Profiles',y='Position',orientation='h',title='Positional coverage'),use_container_width=True)
    b.plotly_chart(px.pie(players,names='league',hole=.55,title='League coverage'),use_container_width=True)
    st.subheader('Scoring leaders');table(players.nlargest(10,'goals'),base+['goals','xg','goals_per90'])
    st.info('All player names, clubs and statistics shown here are fictional. The original historical research is described on the Model evaluation page.')
elif page=='Player explorer':
    a,b,c=st.columns(3);pos=a.selectbox('Position',['All']+positions);league=b.selectbox('League',['All']+leagues);q=c.text_input('Search player')
    mins=st.slider('Minimum minutes',900,3400,900,100)
    d=pd.DataFrame(api('/players',params={'position':'' if pos=='All' else pos,'league':'' if league=='All' else league,'search':q,'min_minutes':mins}))
    if not d.empty:
        st.caption(f'{len(d)} profiles');table(d,base+['goals','assists','xg_per90','pass_accuracy']);download(d,'players.csv')
    else:st.info('No matching players.')
elif page=='Similarity engine':
    pid=choose('Reference player',default='Demo Player 001');a,b,c=st.columns(3);method=a.selectbox('Algorithm',['cosine','knn']);n=b.slider('Recommendations',5,20,10);ex=c.checkbox('Exclude reference club');ls=st.multiselect('Restrict leagues',leagues)
    d=table(api('/recommend','POST',json={'profile_id':pid,'method':method,'n':n,'leagues':ls,'exclude_team':ex}),base+['score'])
    st.caption('Cosine: higher is closer. Euclidean KNN: lower is closer. Neither is a probability.')
    if not d.empty:
        st.plotly_chart(px.bar(d,x='score',y='display_name',color='league',orientation='h').update_yaxes(autorange='reversed'),use_container_width=True);download(d,'recommendations.csv')
elif page=='Player comparison':
    a=choose('Reference player',key='a',default='Demo Player 001');pos=players.set_index('profile_id').loc[a,'position_group'];b=choose('Candidate',players[(players.position_group==pos)&(players.profile_id!=a)],key='b',default='Demo Player 002')
    d=pd.DataFrame(api('/compare','POST',json={'target':a,'candidate':b}));theta=[nice(f) for f in d.feature];fig=go.Figure()
    for col,pid in [('target_percentile',a),('candidate_percentile',b)]:
        v=d[col].tolist();fig.add_trace(go.Scatterpolar(r=v+[v[0]],theta=theta+[theta[0]],fill='toself',name=labels[pid].split(' · ')[0]))
    fig.update_layout(polar={'radialaxis':{'range':[0,100]}},title='Position-relative percentiles');st.plotly_chart(fig,use_container_width=True)
    st.subheader('Explainable distance');st.caption('Contribution to squared Euclidean distance, not cosine similarity. Missing raw metrics remain undefined.');table(d);st.plotly_chart(px.bar(d,x='distance_contribution_pct',y='feature',orientation='h'),use_container_width=True);download(d,'comparison.csv')
elif page=='Smart recruitment':
    pos=st.selectbox('Position',positions);ls=st.multiselect('Leagues',leagues);teams=st.multiselect('Exclude clubs',sorted(players.team.unique()));mins=st.slider('Minimum minutes',900,3400,1500,100);n=st.slider('Shortlist size',5,20,10)
    st.subheader('Metric priorities');cols=st.columns(2);weights={f:cols[i%2].slider(nice(f),0,10,5,key=f'{pos}_{f}') for i,f in enumerate(meta['features'][pos])}
    if sum(weights.values()):
        d=table(api('/recruit','POST',json={'position':pos,'weights':weights,'leagues':ls,'exclude_teams':teams,'min_minutes':mins,'n':n}),base+['score']);st.caption('Weighted positional percentile ranking, not a probability.');
        if not d.empty:download(d,'recruitment.csv')
    else:st.warning('Select at least one positive priority.')
elif page=='Playing styles':
    pos=st.selectbox('Position',positions);d=pd.DataFrame(api('/clusters',params={'position':pos}));d['cluster']=d.cluster.astype(str)
    st.plotly_chart(px.scatter(d,x='PC1',y='PC2',color='cluster',hover_name='display_name',hover_data=['team','league'],title='PCA projection of K-Means clusters'),use_container_width=True)
    table(d.groupby('cluster')[meta['features'][pos]].mean().reset_index());st.caption('Cluster IDs are position-specific. Overlapping clusters and incomplete PCA variance limit tactical interpretation.')
elif page=='Model evaluation':
    st.subheader("Original historical research — not demo results")
    st.write("The original private research used 1,517 matches, 41,880 player-match records and 1,230 eligible outfield profiles from the 2015/16 season.")
    a,b,c=st.columns(3);a.metric('Algorithm agreement','69.87%');b.metric('Temporal overlap','20.0%');c.metric('Random baseline','8.6%')
    st.caption("Historical notebook results reported by the developer; no historical player records are included in this public demo.")
    st.warning("Agreement and temporal overlap are not accuracy. No independent season-level test or transfer outcome labels were available.")
    st.markdown("Historical research source: [StatsBomb Open Data](https://github.com/hudl/open-data). This independent demo is not endorsed by StatsBomb.")
elif page=='Scouting reports':
    pid=choose('Player');p=players.set_index('profile_id').loc[pid];st.subheader(p.display_name);st.write(f'{p.team} · {p.league} · {p.position_group} · {p.season}')
    fs=meta['features'][p.position_group];stats=pd.DataFrame({'Metric':fs,'Value':[p[f] for f in fs]});table(stats)
    rec=pd.DataFrame(api('/recommend','POST',json={'profile_id':pid}));table(rec,base+['score'])
    text=f"# ScoutIQ scouting report: {p.display_name}\n\n{p.team} | {p.league} | {p.season}\n\nMinutes: {p.minutes_played:.1f}\n\n"+'\n'.join(f'- {nice(f)}: {p[f]:.3f}' for f in fs)+'\n\n## Similar players (cosine)\n'+'\n'.join(f'- {r.display_name} ({r.team}): {r.score:.3f}' for r in rec.itertuples())+'\n\nSource: fictional demonstration data. Not real player statistics or transfer advice.\n'
    st.download_button('Download scouting report',text,'scouting_report.md','text/markdown')
else:
    st.write("This public demonstration runs the recommendation engine directly in Streamlit. It does not require a hosted API or database.")
    st.write("The separate FastAPI backend and historical data remain available in the local research edition. Shared shortlist writes are disabled here.")
