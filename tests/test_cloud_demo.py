import os
import subprocess
import sys

def test_cloud_demo():
    env = dict(os.environ, SCOUTIQ_MODE="demo", SCOUTIQ_READ_ONLY="1")
    code = """
from fastapi.testclient import TestClient
from backend.main import app
with TestClient(app) as c:
    assert c.get('/health').json()['profiles']==288
    meta=c.get('/metadata').json()
    assert meta['demo'] and meta['read_only']
    p=c.get('/players').json()[0]
    pid=p['profile_id']
    for method in ['knn','cosine']:
        r=c.post('/recommend',json={'profile_id':pid,'method':method})
        assert r.status_code==200 and len(r.json())==10
        other=r.json()[0]['profile_id']
    assert c.post('/compare',json={'target':pid,'candidate':other}).status_code==200
    assert c.post('/recruit',json={'position':'Striker','weights':{'goals_per90':1}}).status_code==200
    assert c.get('/clusters',params={'position':'Striker'}).status_code==200
    assert c.get('/evaluation').json()['demo']
    assert c.get('/shortlist').status_code==403
    assert c.post('/shortlist',json={'profile_id':pid}).status_code==403
    assert c.delete('/shortlist',params={'profile_id':pid}).status_code==403
"""
    subprocess.run([sys.executable,"-c",code],env=env,check=True)
