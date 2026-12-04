"""Independent fictional fixture data; no third-party player records."""
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

def build_demo(features):
    rng = np.random.default_rng(42)
    rows = []
    for pos, metrics in features.items():
        for i in range(36):
            j = len(rows)+1
            minutes = int(rng.integers(900, 3301))
            row = dict(player_id=j, profile_id=f"demo-{j}", display_name=f"Fictional Player {j:03d}",
                       player_name=f"Fictional Player {j:03d}", team=f"Demo Club {i%12+1:02d}",
                       league=f"Demo League {i%4+1}", season="Fictional", position_group=pos,
                       minutes_played=minutes)
            for metric in sorted(set(m for fs in features.values() for m in fs)):
                scale = 55 if metric in ("passes_per90","carries_per90") else 12 if metric=="pressures_per90" else 2
                row[metric] = float(rng.uniform(65,97) if metric=="pass_accuracy" else rng.gamma(2,scale/2))
            for metric in ("goals","assists","xg"):
                row[metric] = float(row[metric+"_per90"] * minutes/90)
                if metric!="xg": row[metric]=int(round(row[metric]))
            rows.append(row)
    players = pd.DataFrame(rows)
    percentiles = players.copy()
    clusters = []
    for pos, fs in features.items():
        mask = players.position_group == pos
        for feature in fs:
            percentiles.loc[mask, feature+"_percentile"] = players.loc[mask,feature].rank(pct=True)*100
        d = players.loc[mask].copy()
        x = StandardScaler().fit_transform(d[fs])
        d["cluster"] = KMeans(n_clusters=2,random_state=42,n_init=10).fit_predict(x)
        d[["PC1","PC2"]] = PCA(n_components=2).fit_transform(x)
        clusters.append(d)
    return players, percentiles.set_index("profile_id",drop=False), pd.concat(clusters,ignore_index=True)
