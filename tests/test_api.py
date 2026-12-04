import os
import tempfile
os.environ['DATABASE_URL']='sqlite:///'+tempfile.mktemp(suffix='.db')
from fastapi.testclient import TestClient
from backend.main import app,E

def pid(name):return E.players[E.players.display_name==name].iloc[0].profile_id

def test_health():
    with TestClient(app) as c:assert c.get('/health').json()['profiles']==1230

def test_recommend():
    with TestClient(app) as c:
        for m in ['cosine','knn']:
            r=c.post('/recommend',json={'profile_id':pid('Lionel Messi'),'method':m}).json()
            assert len(r)==10 and r[0]['display_name']=='Neymar'
            assert all(x['display_name']!='Lionel Messi' for x in r)

def test_compare():
    with TestClient(app) as c:
        r=c.post('/compare',json={'target':pid('Lionel Messi'),'candidate':pid('Neymar')}).json()
        assert abs(sum(x['distance_contribution_pct'] for x in r)-100)<1e-6

def test_recruit():
    with TestClient(app) as c:
        r=c.post('/recruit',json={'position':'Striker','weights':{'goals_per90':10,'xg_per90':8,'shots_per90':6,'assists_per90':3,'pressures_per90':2},'min_minutes':1500}).json()
        assert r[0]['display_name']=='Zlatan Ibrahimović'
        assert c.post('/recruit',json={'position':'Striker','weights':{'bad':1}}).status_code==400

def test_shortlist():
    with TestClient(app) as c:
        p=pid('Neymar');assert c.post('/shortlist',json={'profile_id':p,'note':'test'}).status_code==200
        assert any(x['profile_id']==p for x in c.get('/shortlist').json());c.delete('/shortlist',params={'profile_id':p});assert not any(x['profile_id']==p for x in c.get('/shortlist').json())

def test_reports():
    with TestClient(app) as c:assert c.get('/evaluation').status_code==200

def test_errors():
    with TestClient(app) as c:
        assert c.post('/recommend',json={'profile_id':'unknown'}).status_code==400
        assert c.post('/recommend',json={'profile_id':pid('Neymar'),'n':0}).status_code==422
