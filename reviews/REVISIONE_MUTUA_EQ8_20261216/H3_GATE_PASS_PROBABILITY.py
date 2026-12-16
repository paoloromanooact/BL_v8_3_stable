import numpy as np
from math import sqrt
def wl(k,n,z=1.959964):
    p=k/n; c=(p+z*z/(2*n))/(1+z*z/n); h=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n); return c-h
rng=np.random.default_rng(0); N=1000; R=4000
# continuous estimator, exact calibration; reference N sims, N new; MC rank p=(1+cnt)/(N+1)
def cov_sample(shift=0.0, scale=1.0):
    ref=rng.normal(size=N); new=rng.normal(shift,scale,size=N)
    ref.sort()
    le=np.searchsorted(ref,new,side='right'); ge=N-np.searchsorted(ref,new,side='left')
    ple=(1+le)/(N+1); pge=(1+ge)/(N+1)
    two=((ple>0.025)&(pge>0.025)).sum(); one=(ple>0.05).sum()
    return two,one
for label,sh,sc in (('calibrated',0,1),('scale1.3',0,1.3),('scale1.5',0,1.5),('shift0.5',0.5,1)):
    S=np.array([cov_sample(sh,sc) for _ in range(R)])
    print(label,'mean two %.3f one %.3f'%(S[:,0].mean()/N,S[:,1].mean()/N))
    for c in (0.92,0.91,0.90,0.89,0.88):
        p2=np.mean([wl(k,N)>=c for k in S[:,0]]); p1=np.mean([wl(k,N)>=c for k in S[:,1]])
        print('  gate',c,'pass two %.3f one %.3f  joint12(indep) %.3f'%(p2,p1,(p2**6)*(p1**6)))
