import os
from sqlalchemy import create_engine, MetaData, Table, Column, String, Text, select, delete, insert
from sqlalchemy.exc import IntegrityError
from backend.engine import ROOT
url=os.getenv('DATABASE_URL',f'sqlite:///{ROOT / "shortlist.db"}')
engine=create_engine(url, pool_pre_ping=True, connect_args={'check_same_thread':False} if url.startswith('sqlite') else {})
meta=MetaData()
shortlist=Table('shortlist',meta,Column('profile_id',String(300),primary_key=True),Column('note',Text,nullable=False))
def init(): meta.create_all(engine)
def list_items():
    with engine.connect() as c: return [dict(r) for r in c.execute(select(shortlist)).mappings()]
def add(pid,note):
    try:
        with engine.begin() as c: c.execute(insert(shortlist).values(profile_id=pid,note=note))
    except IntegrityError:
        with engine.begin() as c: c.execute(shortlist.update().where(shortlist.c.profile_id==pid).values(note=note))
def remove(pid):
    with engine.begin() as c: c.execute(delete(shortlist).where(shortlist.c.profile_id==pid))
