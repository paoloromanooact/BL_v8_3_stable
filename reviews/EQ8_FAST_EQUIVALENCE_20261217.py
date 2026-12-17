import sys, time, json; sys.path.insert(0,'scripts')
import numpy as np
import eq8_b1_mwo as B, eq8_hmi_r1 as E, eq8_fast as F
S=B.setup(); gen=B.generator(B.synthetic_response(S), S); S["gen"]=gen
keys=("detect","form2","s0","pred1","eq19","delta","a","tau")
out=[]
for lev, seeds in (("C2",(1,2,3,4)),("R1",(5,))):
    for sd in seeds:
        rng=np.random.default_rng(sd)
        y=B.mean_for({"kind":"M2","delta":0.2} if sd%2 else {"kind":"M1"}, gen, S)+B.noise(rng,gen,S,{})
        lv=S["lv"][lev]; P=S["P"][lev]; yy=lv.aggregate(y)
        F.uninstall(E); t=time.time(); a=E.procedure(yy,lv,P,S["ref"],True); ta=time.time()-t
        F.install(E); t=time.time(); b=E.procedure(yy,lv,P,S["ref"],True); tb=time.time()-t
        row=dict(level=lev,seed=sd,t_runner=round(ta,1),t_fast=round(tb,1),
                 diffs={k:float(abs(a[k]-b[k])) for k in keys},
                 margins=max(abs(a["margins"][m]-b["margins"][m]) for m in a["margins"]),
                 tau_profile=float(np.max(np.abs(np.array(a["tau_profile"])-np.array(b["tau_profile"])))))
        print(json.dumps(row), flush=True); out.append(row)
