from pathlib import Path
import json
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from .engine import Engine, records

class DemoEngine(Engine):
    def __init__(self):
        self.features = json.loads(Path(__file__).with_name("features.json").read_text())
        rng = np.random.default_rng(42)
        rows = []
        for j, (pos, fs) in enumerate(self.features.items()):
            for i in range(36):
                n = j*36+i+1
                minutes = int(rng.integers(900,3301))
                attack = pos in ("Striker","Winger","Attacking Midfielder")
                latent = rng.lognormal(0,.4)
                goals = int(rng.poisson((.32 if attack else .05)*minutes/90*latent))
                assists = int(rng.poisson((.19 if attack else .08)*minutes/90*latent))
                shots = max(goals,int(rng.poisson((2 if attack else .6)*minutes/90*latent)))
                d = dict(player_id=n,profile_id=f"demo-{n}",display_name=f"Demo Player {n:03d}",
                         team=f"Fictional Club {i%12+1:02d}",league=f"Demo League {i%4+1}",
                         position_group=pos,minutes_played=minutes,season="Fictional season",
                         goals=goals,assists=assists,shots_per90=shots*90/minutes,
                         goals_per90=goals*90/minutes,assists_per90=assists*90/minutes,
                         xg_per90=shots*90/minutes*rng.uniform(.07,.22),pass_accuracy=rng.uniform(62,94))
                d["xg"]=d["xg_per90"]*minutes/90
                for f,mean in {"key_passes_per90":1.5,"successful_dribbles_per90":1.4,
                    "carries_per90":35,"pressures_per90":15,"passes_per90":45,
                    "ball_recoveries_per90":5,"interceptions_per90":2,
                    "tackle_attempts_per90":2,"clearances_per90":3,"blocks_per90":1}.items():
                    d[f]=float(rng.lognormal(np.log(mean),.45))
                rows.append(d)
        self.players=pd.DataFrame(rows)
        self.percentiles=self.players.copy().set_index("profile_id",drop=False)
        self.groups={}
        chunks=[]
        for pos,fs in self.features.items():
            d=self.players[self.players.position_group==pos].reset_index(drop=True)
            x=StandardScaler().fit_transform(d[fs])
            self.groups[pos]=(d,x)
            mask=self.percentiles.position_group==pos
            for f in fs:
                self.percentiles.loc[mask,f+"_percentile"]=self.percentiles.loc[mask,f].rank(pct=True)*100
            c=d.copy()
            c["cluster"]=KMeans(n_clusters=2,random_state=42,n_init=10).fit_predict(x)
            c[["PC1","PC2"]]=PCA(n_components=2).fit_transform(x)
            chunks.append(c)
        self.clusters=pd.concat(chunks,ignore_index=True)
        self.metadata={"mode":"demo","total_matches":0,"player_match_records":0}
    def dispatch(self,path,method="GET",**kw):
        p=kw.get("params",{}); j=kw.get("json",{})
        if path=="/metadata":return {**self.metadata,"features":self.features,"leagues":sorted(self.players.league.unique())}
        if path=="/players":
            d=self.players
            if p.get("position"):d=d[d.position_group==p["position"]]
            if p.get("league"):d=d[d.league==p["league"]]
            if p.get("search"):d=d[d.display_name.str.contains(p["search"],case=False,regex=False)]
            return records(d[d.minutes_played>=p.get("min_minutes",900)])
        if path=="/recommend":return self.recommend(j["profile_id"],j.get("method","cosine"),j.get("n",10),j.get("leagues"),j.get("exclude_team",False),j.get("min_minutes",900))
        if path=="/compare":return self.compare(j["target"],j["candidate"])
        if path=="/recruit":return self.recruit(**j)
        if path=="/clusters":return records(self.clusters[self.clusters.position_group==p["position"]])
        raise ValueError("Unsupported operation in read-only demo")
