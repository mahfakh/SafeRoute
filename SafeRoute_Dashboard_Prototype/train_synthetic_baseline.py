"""Train a standard-library logistic regression on synthetic labels only.
This is a pipeline example, not a validated flood prediction model.
"""
import csv, json, math, random
from datetime import date
from pathlib import Path

ROOT=Path(__file__).resolve().parent
INPUT=ROOT/"synthetic_training_data.csv"
OUTPUT=ROOT/"synthetic_baseline_model.json"
FEATURES=["precipitation_24h_scenario_mm","precipitation_72h_scenario_mm","temperature_max_c","wind_speed_max_kmh","rp50_max_depth_m","road_exposure_fraction","road_length_m"]
TARGET="synthetic_flood_proxy_label"
rng=random.Random(20261210)
with INPUT.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
rows.sort(key=lambda r:r["weather_date"])
cut=int(len(rows)*.8); train=rows[:cut]; test=rows[cut:]
X=[[float(r[k]) for k in FEATURES] for r in train]; y=[int(r[TARGET]) for r in train]
means=[sum(row[j] for row in X)/len(X) for j in range(len(FEATURES))]
scales=[]
for j,m in enumerate(means):
    sd=math.sqrt(sum((row[j]-m)**2 for row in X)/len(X)); scales.append(sd or 1.0)
def vector(r): return [(float(r[k])-means[j])/scales[j] for j,k in enumerate(FEATURES)]
def sigmoid(z): return 1/(1+math.exp(-max(-30,min(30,z))))
weights=[0.0]*len(FEATURES); bias=0.0; lr=.035; batch=128; epochs=16; order=list(range(len(train)))
for epoch in range(epochs):
    rng.shuffle(order)
    for start in range(0,len(order),batch):
        ids=order[start:start+batch]; grad=[0.0]*len(weights); gb=0.0
        for i in ids:
            x=vector(train[i]); p=sigmoid(bias+sum(a*b for a,b in zip(weights,x))); e=p-y[i]; gb+=e
            for j in range(len(weights)): grad[j]+=e*x[j]
        n=len(ids); bias-=lr*gb/n
        for j in range(len(weights)): weights[j]-=lr*(grad[j]/n+0.001*weights[j])

yt=[int(r[TARGET]) for r in test]; probs=[sigmoid(bias+sum(a*b for a,b in zip(weights,vector(r))) ) for r in test]; pred=[int(p>=.5) for p in probs]
acc=sum(a==b for a,b in zip(yt,pred))/len(yt); tp=sum(a==1 and b==1 for a,b in zip(yt,pred)); fp=sum(a==0 and b==1 for a,b in zip(yt,pred)); fn=sum(a==1 and b==0 for a,b in zip(yt,pred))
model={"model_type":"standard-library logistic regression","features":FEATURES,"means":means,"scales":scales,"weights":weights,"bias":bias,"target":TARGET,"label_source":"SYNTHETIC_RULE_v1","training_rows":len(train),"test_rows":len(test),"temporal_split_after":test[0]["weather_date"],"synthetic_test_metrics":{"accuracy":round(acc,4),"precision":round(tp/(tp+fp),4) if tp+fp else 0,"recall":round(tp/(tp+fn),4) if tp+fn else 0},"warning":"Metrics only compare model with a synthetic procedural label; they do not validate real flood, road impact, or closure prediction. Never use operationally."}
OUTPUT.write_text(json.dumps(model,indent=2),encoding="utf-8")
print(f"Saved {OUTPUT}; train={len(train):,}; test={len(test):,}; synthetic accuracy={acc:.3f}")
print("WARNING: this model learns a synthetic proxy label, not observed floods or closures.")
