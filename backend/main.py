from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Literal
import pandas as pd
import os
from backend.engine import Engine, ROOT, records
from backend import db
E=Engine()
READ_ONLY = E.demo or os.getenv("SCOUTIQ_READ_ONLY", "0") == "1" or bool(os.getenv("RENDER"))
def require_writable():
    if READ_ONLY: raise HTTPException(403, "Shortlist disabled in read-only mode")
@asynccontextmanager
async def lifespan(app):
    if not READ_ONLY: db.init()
    yield
app=FastAPI(title='ScoutIQ API',version='1.0.0',lifespan=lifespan)
class Recommend(BaseModel):
    profile_id:str
    method:Literal['cosine','knn']='cosine'
    n:int=Field(10,ge=1,le=50)
    leagues:list[str]=[]
    exclude_team:bool=False
    min_minutes:int=Field(900,ge=900)
class Compare(BaseModel):
    target:str
    candidate:str
class Recruit(BaseModel):
    position:str
    weights:dict[str,float]
    leagues:list[str]=[]
    exclude_teams:list[str]=[]
    min_minutes:int=Field(900,ge=900)
    n:int=Field(10,ge=1,le=50)
class Shortlist(BaseModel):
    profile_id:str
    note:str=Field('',max_length=2000)
def safe(fn,*a,**kw):
    try:return fn(*a,**kw)
    except ValueError as e:raise HTTPException(400,str(e)) from e
@app.get('/health')
def health():return {'status':'ok','profiles':len(E.players)}
@app.get('/metadata')
def metadata():return {**E.metadata,'demo':E.demo,'read_only':READ_ONLY,'features':E.features,'leagues':sorted(E.players.league.unique().tolist())}
@app.get('/players')
def players(position:str='',league:str='',search:str='',min_minutes:int=Query(900,ge=900),limit:int=Query(2000,ge=1,le=2000)):
    d=E.players
    if position:d=d[d.position_group==position]
    if league:d=d[d.league==league]
    if search:d=d[d.display_name.str.contains(search,case=False,regex=False,na=False)]
    return records(d[d.minutes_played>=min_minutes].head(limit))
@app.post('/recommend')
def recommend(req:Recommend):return safe(E.recommend,req.profile_id,req.method,req.n,req.leagues,req.exclude_team,req.min_minutes)
@app.post('/compare')
def compare(req:Compare):return safe(E.compare,req.target,req.candidate)
@app.post('/recruit')
def recruit(req:Recruit):return safe(E.recruit,**req.model_dump())
@app.get('/clusters')
def clusters(position:str):return records(E.clusters[E.clusters.position_group==position])
@app.get('/evaluation')
def evaluation():
    if E.demo: return {'demo': True}
    names=['temporal_validation_summary','optimization_summary','cluster_stability','pca_evaluation','preprocessing_experiments','clustering_evaluation']
    return {n:records(pd.read_csv(ROOT/'reports'/f'{n}.csv')) for n in names}
@app.get('/shortlist')
def shortlist():
    require_writable()
    return [{**r,'player':safe(E.profile,r['profile_id'])['display_name']} for r in db.list_items()]
@app.post('/shortlist')
def save(req:Shortlist):
    require_writable()
    safe(E.profile,req.profile_id);db.add(req.profile_id,req.note);return {'status':'saved'}
@app.delete('/shortlist')
def remove(profile_id:str):
    require_writable()
    db.remove(profile_id);return {'status':'removed'}
