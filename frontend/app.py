import os
import requests
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title='ScoutIQ | Football intelligence',page_icon='⚽',layout='wide')
API=os.getenv('SCOUTIQ_API_URL','http://127.0.0.1:8000').rstrip('/')
st.markdown('''<style>.block-container{padding-top:2rem;max-width:1450px} [data-testid="stMetric"]{background:#142333;border:1px solid #26394a;border-radius:12px;padding:16px} [data-testid="stMetricValue"]{color:#55e2a0} h1,h2,h3{letter-spacing:-.035em} .eyebrow{color:#55e2a0;font-size:.78rem;font-weight:700;letter-spacing:.18em} </style>''',unsafe_allow_html=True)
def api(path,method='GET',**kw):
    try:
        r=requests.request(method,API+path,timeout=30,**kw);r.raise_for_status();return r.json()
    except requests.RequestException as e:
        st.error(f'API request failed: {e}');st.stop()
@st.cache_data(ttl=300)
def initial():return api('/metadata'),pd.DataFrame(api('/players'))
meta,players=initial(); demo=meta.get('demo',False); read_only=meta.get('read_only',False); positions=list(meta['features']); leagues=meta['leagues']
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
    st.caption('FICTIONAL PUBLIC DEMO' if demo else 'RECRUITMENT INTELLIGENCE / 2015–16')
    pages=['Overview','Player explorer','Similarity engine','Player comparison','Smart recruitment','Playing styles','Model evaluation','Scouting reports']
    if not read_only: pages.append('Shortlist')
    page=st.radio('Workspace',pages,label_visibility='collapsed')
    st.divider();st.caption('Independent synthetic data' if demo else 'Historical research edition · StatsBomb Open Data');st.caption('Not a live transfer database. Scores are not transfer success probabilities.')
st.markdown('<div class="eyebrow">SCOUTIQ / '+('FICTIONAL PUBLIC DEMO' if demo else 'HISTORICAL RESEARCH EDITION')+'</div>',unsafe_allow_html=True)
if demo: st.info('All player names, clubs and statistics are fictional. This demo illustrates the software, not real football findings.')
st.title(page)
if page=='Overview':
    st.write('Discover statistically similar footballers and build data-driven recruitment shortlists across four leagues.')
    for c,(label,value) in zip(st.columns(4),([('Clubs',players.team.nunique()),('Leagues',players.league.nunique())] if demo else [('Matches',meta['total_matches']),('Player-match records',meta['player_match_records'])])+[('Outfield profiles',len(players)),('Position groups',len(positions))]):c.metric(label,f'{value:,}')
    a,b=st.columns(2)
    a.plotly_chart(px.bar(players.position_group.value_counts().rename_axis('Position').reset_index(name='Profiles'),x='Profiles',y='Position',orientation='h',title='Positional coverage'),use_container_width=True)
    b.plotly_chart(px.pie(players,names='league',hole=.55,title='League coverage'),use_container_width=True)
    st.subheader('Scoring leaders');table(players.nlargest(10,'goals'),base+['goals','xg','goals_per90'])
    if not demo: st.info('Data covers the 2015/16 season. Outfield profiles require 900 regulation-time minutes. Cross-league metrics are not adjusted for opposition or possession.')
elif page=='Player explorer':
    a,b,c=st.columns(3);pos=a.selectbox('Position',['All']+positions);league=b.selectbox('League',['All']+leagues);q=c.text_input('Search player')
    mins=st.slider('Minimum minutes',900,3400,900,100)
    d=pd.DataFrame(api('/players',params={'position':'' if pos=='All' else pos,'league':'' if league=='All' else league,'search':q,'min_minutes':mins}))
    if not d.empty:
        st.caption(f'{len(d)} profiles');table(d,base+['goals','assists','xg_per90','pass_accuracy']);download(d,'players.csv')
    else:st.info('No matching players.')
elif page=='Similarity engine':
    pid=choose('Reference player',default='Lionel Messi');a,b,c=st.columns(3);method=a.selectbox('Algorithm',['cosine','knn']);n=b.slider('Recommendations',5,20,10);ex=c.checkbox('Exclude reference club');ls=st.multiselect('Restrict leagues',leagues)
    d=table(api('/recommend','POST',json={'profile_id':pid,'method':method,'n':n,'leagues':ls,'exclude_team':ex}),base+['score'])
    st.caption('Cosine: higher is closer. Euclidean KNN: lower is closer. Neither is a probability.')
    if not d.empty:
        st.plotly_chart(px.bar(d,x='score',y='display_name',color='league',orientation='h').update_yaxes(autorange='reversed'),use_container_width=True);download(d,'recommendations.csv')
elif page=='Player comparison':
    a=choose('Reference player',key='a',default='Lionel Messi');pos=players.set_index('profile_id').loc[a,'position_group'];b=choose('Candidate',players[(players.position_group==pos)&(players.profile_id!=a)],key='b',default='Neymar')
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
    if demo:
        st.info('Historical evaluation reports are retained in the private research edition. Synthetic fixtures are not evidence of real-world model performance.')
        st.stop()
    e=api('/evaluation');a,b,c=st.columns(3);a.metric('Algorithm agreement','69.87%');b.metric('Temporal overlap','20.0%');c.metric('Random baseline','8.6%')
    st.plotly_chart(px.bar(pd.DataFrame(e['temporal_validation_summary']),x='position',y=['stability','random_baseline'],barmode='group',title='Top-10 temporal overlap (%)'),use_container_width=True)
    for k in ['optimization_summary','cluster_stability','pca_evaluation','preprocessing_experiments','clustering_evaluation']:
        with st.expander(nice(k)):table(e[k])
    st.warning('Agreement and temporal stability are not accuracy. Optimization used the same validation period; no independent season-level test or transfer outcome labels are available.')
elif page=='Scouting reports':
    pid=choose('Player');p=players.set_index('profile_id').loc[pid];st.subheader(p.display_name);st.write(f'{p.team} · {p.league} · {p.position_group} · {p.season}')
    fs=meta['features'][p.position_group];stats=pd.DataFrame({'Metric':fs,'Value':[p[f] for f in fs]});table(stats)
    rec=pd.DataFrame(api('/recommend','POST',json={'profile_id':pid}));table(rec,base+['score'])
    text=f"# ScoutIQ scouting report: {p.display_name}\n\n{p.team} | {p.league} | {p.season}\n\nMinutes: {p.minutes_played:.1f}\n\n"+'\n'.join(f'- {nice(f)}: {p[f]:.3f}' for f in fs)+'\n\n## Similar players (cosine)\n'+'\n'.join(f'- {r.display_name} ({r.team}): {r.score:.3f}' for r in rec.itertuples())+'\n\nSource: '+('Independent synthetic fixtures; fictional statistics.' if demo else 'StatsBomb Open Data. Historical statistics; not transfer advice.')+'\n'
    st.download_button('Download scouting report',text,'scouting_report.md','text/markdown')
else:
    st.warning('Local/shared demo shortlist — no user accounts or access isolation. Do not enter confidential information.')
    pid=choose('Add player');note=st.text_area('Scouting note',max_chars=2000)
    if st.button('Save to shortlist'):api('/shortlist','POST',json={'profile_id':pid,'note':note});st.success('Saved')
    d=table(api('/shortlist'))
    if not d.empty:
        remove=st.selectbox('Remove player',d.profile_id.tolist(),format_func=lambda x:labels[x]);
        if st.button('Remove'):api('/shortlist','DELETE',params={'profile_id':remove});st.rerun()
        download(d,'shortlist.csv')
