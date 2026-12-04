from pathlib import Path
import json
import os
from backend.demo import build_demo
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.metrics.pairwise import cosine_similarity, euclidean_distances

ROOT = Path(__file__).resolve().parents[1]
def load(name):
    d = pd.read_csv(ROOT / 'data' / (name + '.csv'))
    d['profile_id'] = d['player_id'].astype(str)+'|'+d['team']+'|'+d['league']+'|'+d['season']
    return d

def records(df):
    return json.loads(df.to_json(orient='records', double_precision=12))

class Engine:
    def __init__(self):
        self.demo = os.getenv("SCOUTIQ_MODE", "historical").lower() == "demo"
        if self.demo:
            self.features = json.loads((ROOT/'backend/demo_features.json').read_text())
            self.players, self.percentiles, self.clusters = build_demo(self.features)
            self.metadata = {"season":"Fictional","total_matches":0,"player_match_records":0,
                             "data_source":"Independent synthetic fixtures","outfield_profiles":len(self.players)}
        else:
            self.players = load('model_dataset')
            self.percentiles = load('player_percentiles').set_index('profile_id',drop=False)
            self.clusters = load('clustered_players')
            self.features = json.loads((ROOT/'models/position_features.json').read_text())
            self.metadata = json.loads((ROOT/'models/project_metadata.json').read_text())
        self.groups = {}
        for pos, features in self.features.items():
            d = self.players[self.players.position_group == pos].reset_index(drop=True)
            x = StandardScaler().fit_transform(SimpleImputer(strategy='median').fit_transform(d[features]))
            self.groups[pos] = (d,x)
    def profile(self, pid):
        d = self.players[self.players.profile_id == pid]
        if d.empty: raise ValueError('Unknown player profile')
        return d.iloc[0]
    def recommend(self,pid,method='cosine',n=10,leagues=None,exclude_team=False,min_minutes=900):
        p = self.profile(pid); d,x = self.groups[p.position_group]
        i = d.index[d.profile_id == pid][0]
        r = d.copy()
        if method=='cosine':
            r['score'] = cosine_similarity(x[i:i+1],x)[0]; ascending=False
        elif method=='knn':
            r['score'] = euclidean_distances(x[i:i+1],x)[0]; ascending=True
        else: raise ValueError('Invalid method')
        r = r[(r.player_id != p.player_id)&(r.minutes_played>=min_minutes)]
        if leagues: r=r[r.league.isin(leagues)]
        if exclude_team: r=r[r.team!=p.team]
        return records(r.sort_values('score',ascending=ascending,kind='stable').drop_duplicates('player_id').head(n))
    def compare(self,a,b):
        p,q=self.profile(a),self.profile(b)
        if p.position_group!=q.position_group: raise ValueError('Choose profiles in the same position')
        fs=self.features[p.position_group]; d,x=self.groups[p.position_group]
        i,j=[d.index[d.profile_id==z][0] for z in (a,b)]
        diff=(x[i]-x[j])**2; total=diff.sum()
        rows=[]
        for k,f in enumerate(fs):
            rows.append(dict(feature=f,target_value=p[f],candidate_value=q[f],target_percentile=self.percentiles.loc[a,f+'_percentile'],candidate_percentile=self.percentiles.loc[b,f+'_percentile'],standardized_difference=np.sqrt(diff[k]),distance_contribution_pct=100*diff[k]/total if total else 0))
        return records(pd.DataFrame(rows))
    def recruit(self,position,weights,leagues=None,exclude_teams=None,min_minutes=900,n=10):
        if position not in self.features or not weights or any(f not in self.features[position] or not np.isfinite(w) or w<0 for f,w in weights.items()) or sum(weights.values())<=0: raise ValueError('Invalid recruitment weights')
        d=self.percentiles[self.percentiles.position_group==position].copy()
        d=d[d.minutes_played>=min_minutes]
        if leagues: d=d[d.league.isin(leagues)]
        if exclude_teams: d=d[~d.team.isin(exclude_teams)]
        d['score']=sum(d[f+'_percentile']*w/sum(weights.values()) for f,w in weights.items() if w>0)
        return records(d.dropna(subset=['score']).sort_values('score',ascending=False,kind='stable').drop_duplicates('player_id').head(n))
