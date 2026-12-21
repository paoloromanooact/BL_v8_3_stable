#!/usr/bin/env python3
"""Prototipo D per revisione reciproca: griglia degli eventi, dinamica e simulatore sintetico.
Non apre i valori osservati dei proxy per stimare alcun modello, non produce un fit, non congela un protocollo.
"""
from dataclasses import dataclass
from pathlib import Path
import json
import sys

import numpy as np
import pandas as pd

from audit_d import MWO, INPUTS, CR_START, CR_COMPOSITE, CR_END, time_of_cr


@dataclass(frozen=True)
class Dynamics:
    k: float
    mu: float
    Omega: float
    sigma_a: float
    lam: float
    q: float
    r: float  # q * tau**2; years**2 / (sqrt(SSN))**2

    def __post_init__(self):
        if min(self.k, self.mu, self.Omega, self.lam) <= 0 or min(self.q, self.r, self.sigma_a) < 0:
            raise ValueError('invalid dynamics parameters')

    def drift(self, state):
        b, v = np.moveaxis(np.asarray(state), -1, 0)
        den = 1 + self.q*b*b + self.r*v*v
        return np.stack((v, -self.k*self.Omega*b + (self.mu/den-self.lam)*v), axis=-1)


@dataclass(frozen=True)
class Discrepancy:
    sd_b: float = 1.503  # historical S36 marginal discrepancy
    frac_b: float = .5   # provisional synthetic setting (variance fraction)
    corr_b_yr: float = .15
    sd_a: float = .10    # additional correlated discrepancy beyond external observation error
    corr_a_yr: float = .25

    def __post_init__(self):
        if self.sd_b <= 0 or not 0 <= self.frac_b < 1 or self.sd_a < 0 or min(self.corr_b_yr,self.corr_a_yr) <= 0:
            raise ValueError('invalid observation discrepancy parameters')


def event_template(conservative=False):
    """Event times and external uncertainties only. No fitted calibration and no interpolation as observations."""
    tor = pd.DataFrame({'cr': np.arange(CR_START, CR_END+1)})
    tor['t'] = time_of_cr(tor.cr)
    tor['obs_b'] = True
    tor['a_source'] = ''
    tor['a_block'] = ''
    tor['sd_a_ind'] = np.nan
    pol = pd.read_csv(MWO/INPUTS['composite'], usecols=['cr','latitude_deg','source','instrument','fill_abs_uncertainty_1e22Mx','poloidal_hmi_scale_1e22Mx'])
    pol = pol.loc[pol.latitude_deg.eq(60)&pol.cr.between(CR_COMPOSITE,CR_END)&pol.source.ne('interpolated')&pol.poloidal_hmi_scale_1e22Mx.notna()].copy()
    # W1 cycle blocks, exact documented CR convention. No comparison to the toroidal series.
    starts = pd.to_datetime(['1976-03-01','1986-09-01','1996-08-01','2008-12-01','2019-12-01'])
    edges = np.floor(1+(starts.to_julian_date().to_numpy()-2398167.329)/27.2753).astype(int)
    names = []
    for r in pol.itertuples():
        if r.source=='WSO_fill_local': name='WSO_fill'
        elif r.instrument=='HMI': name='HMI'
        elif r.instrument=='MDI': name='MDI'
        elif r.instrument=='MWO_POLFIL': name=f'MWO_b{np.searchsorted(edges,r.cr,side="right")}'
        else: raise ValueError(f'unknown source {r.source}/{r.instrument}')
        names.append(name)
    pol['a_block'] = names
    pol['a_source'] = pol.source
    pol['sd_a_ind'] = np.maximum(.1495,pol.fill_abs_uncertainty_1e22Mx.fillna(0))
    ev = tor.drop(columns=['a_source','a_block','sd_a_ind']).merge(pol[['cr','a_source','a_block','sd_a_ind']],on='cr',how='left',validate='one_to_one')
    ev['a_source'] = ev.a_source.fillna(''); ev['a_block'] = ev.a_block.fillna('')
    fac = pd.read_csv(MWO/INPUTS['faculae'],usecols=['t','F_se','a_fac_1e22Mx'])
    fac = fac.loc[(fac.t<time_of_cr(CR_COMPOSITE))&fac.a_fac_1e22Mx.notna()].copy()
    c = pd.read_csv(MWO/INPUTS['faculae_cal']).set_index('statistic').value
    k,sk,s_res = (float(c[i]) for i in ('k_F_1e22Mx_per_count','sigma_k','s_res_1e22Mx'))
    fac = pd.DataFrame({'cr':np.nan,'t':fac.t,'obs_b':False,'a_source':'faculae_annual','a_block':'faculae',
                        'sd_a_ind':np.hypot(k*fac.F_se,s_res)})
    ev = pd.concat([ev,fac],ignore_index=True).sort_values('t',kind='stable').reset_index(drop=True)
    ev['obs_a'] = ev.a_block.ne('')
    assert np.all(np.diff(ev.t)>=0) and ev.obs_b.sum()==2038 and ev.obs_a.sum()==845
    assert ev.loc[ev.obs_a,'sd_a_ind'].gt(0).all()
    coef = pd.read_csv(MWO/INPUTS['coefficients']).query('latitude_deg == 60')
    sd = {'HMI':0.,'faculae':sk/k}
    divisor = 1. if conservative else 1.96
    for r in coef.itertuples():
        if r.instrument=='MWO_POLFIL': sd[f'MWO_b{int(r.block)}']=float(r.total_rel)/divisor
        elif r.instrument=='MDI': sd['MDI']=float(r.total_rel)/divisor
    sd['WSO_fill']=sd['MWO_b1']
    assert set(ev.a_block)-{''} <= sd.keys()
    return ev,sd


def heun(p,state,h,rng):
    noise=np.array([0.,p.Omega*p.sigma_a*np.sqrt(h)*rng.standard_normal()])
    first=p.drift(state)
    predictor=state+h*first+noise
    return state+0.5*h*(first+p.drift(predictor))+noise


def propagate(p,state,span,rng,dt=.01):
    if span<0 or dt<=0: raise ValueError('invalid interval')
    n=int(np.ceil(span/dt))
    if n==0: return state.copy()
    h=span/n  # exact time of the next observation, including faculae years
    for _ in range(n): state=heun(p,state,h,rng)
    if not np.isfinite(state).all(): raise FloatingPointError('non-finite trajectory')
    return state


def simulate_latent(p,events,rng,dt=.01,spin=300.,burn=100.):
    state=np.array([5.,0.]); deterministic=Dynamics(p.k,p.mu,p.Omega,0.,p.lam,p.q,p.r)
    state=propagate(deterministic,state,spin,rng,dt)
    state=propagate(p,state,burn,rng,dt)
    values=np.empty((len(events),2)); previous=float(events.t.iloc[0])
    for i,t in enumerate(events.t):
        state=propagate(p,state,t-previous,rng,dt); values[i]=state; previous=t
    return values


def draw_external_scales(sd,rng):
    """Positive scale factors with externally specified mean 1 and relative sd, drawn once per block."""
    scales={}
    for name,s in sd.items():
        variance=np.log1p(s*s)
        scales[name]=float(np.exp(rng.normal(-variance/2,np.sqrt(variance)))) if s else 1.
    return scales


def simulate_observations(p,d,events,sd,latent,rng):
    """Generate synthetic observations. Shared discrepancy and external scale draws common to all events in each block."""
    scales=draw_external_scales(sd,rng)
    sigma_b=d.sd_b*np.sqrt(d.frac_b)
    sigma_ind=d.sd_b*np.sqrt(1-d.frac_b)
    etab=rng.normal(0,sigma_b); etaa=rng.normal(0,d.sd_a)
    B=np.full(len(events),np.nan); A=B.copy()
    previous=float(events.t.iloc[0])
    for i,e in enumerate(events.itertuples()):
        span=e.t-previous
        phi_b=np.exp(-span/d.corr_b_yr); phi_a=np.exp(-span/d.corr_a_yr)
        etab=phi_b*etab+sigma_b*np.sqrt(-np.expm1(-2*span/d.corr_b_yr))*rng.standard_normal()
        etaa=phi_a*etaa+d.sd_a*np.sqrt(-np.expm1(-2*span/d.corr_a_yr))*rng.standard_normal()
        if e.obs_b: B[i]=latent[i,0]+etab+rng.normal(0,sigma_ind)
        if e.obs_a: A[i]=scales[e.a_block]*latent[i,1]/p.Omega+etaa+rng.normal(0,e.sd_a_ind)
        previous=e.t
    return B,A,scales


def selftest(audit):
    ev,sd=event_template(); _,wide=event_template(True)
    assert sd['HMI']==wide['HMI']==0 and np.isclose(sd['faculae'],wide['faculae'])
    for name in set(sd)-{'HMI','faculae'}: assert np.isclose(wide[name],1.96*sd[name])
    assert ev.loc[ev.obs_a,'a_source'].value_counts().to_dict()=={'composite':761,'faculae_annual':58,'WSO_fill_local':26}
    old=audit['synthetic']['previous_S25_median']; q=1/old['B0']**2
    static=Dynamics(old['k'],old['mu'],old['Omega'],old['sigma'],old['lam'],q,0.)
    test=np.array([[10.,3.],[-7.,-4.],[0.,0.]])
    drift=static.drift(test)
    expected=-old['k']*old['Omega']*test[:,0]+(old['mu']/(1+(test[:,0]/old['B0'])**2)-old['lam'])*test[:,1]
    assert np.allclose(drift[:,1],expected,atol=1e-14)
    # Energy identity, for the deterministic drift of either form.
    p=Dynamics(static.k,static.mu,static.Omega,static.sigma_a,static.lam,static.q,static.q*9.)
    de=p.k*p.Omega*test[:,0]*p.drift(test)[:,0]+test[:,1]*p.drift(test)[:,1]
    den=1+p.q*test[:,0]**2+p.r*test[:,1]**2
    assert np.allclose(de,(p.mu/den-p.lam)*test[:,1]**2,atol=1e-14)
    assert np.array_equal(propagate(p,test[0],0.,np.random.default_rng(42)),test[0])
    # Entire example trajectory generated on the real pattern of events, but with fully synthetic values.
    seed=90_510_021  # a preparatory test only, outside the future D seed reservation
    match=next(r for r in audit['synthetic']['matched_amplitude_scenarios'] if r['anchor']=='higher_gain_synthetic' and r['tau_yr']==2)
    p=Dynamics(static.k,match['mu'],static.Omega,static.sigma_a,match['lam'],match['q'],match['q']*match['tau_yr']**2)
    latent=simulate_latent(p,ev,np.random.default_rng(seed))
    b,a,c=simulate_observations(p,Discrepancy(),ev,sd,latent,np.random.default_rng(seed+1))
    b2,a2,c2=simulate_observations(p,Discrepancy(),ev,sd,latent,np.random.default_rng(seed+1))
    assert np.array_equal(b,b2,equal_nan=True) and np.array_equal(a,a2,equal_nan=True) and c==c2 and c['HMI']==1.
    assert np.array_equal(np.isfinite(b),ev.obs_b) and np.array_equal(np.isfinite(a),ev.obs_a)
    assert np.isfinite(latent).all()
    return {'status':'SELFTEST sintetico, nessun confronto con segnali osservati','seed_synthetic_only':seed,
            'event_rows':len(ev),'b_observations':int(ev.obs_b.sum()),'a_observations':int(ev.obs_a.sum()),
            'scale_blocks':{name:int(ev.a_block.eq(name).sum()) for name in sd},'external_relative_sd':sd,
            'external_relative_sd_conservative':wide,'tested_reference_delta':match['delta_at_ref'],
            'finite_latent_states':len(latent),'checks':['tau=0 equals S25 A1','energy identity','zero time step',
              'exact event times','one shared scale per block','reference HMI factor fixed','mask and reproducibility']}


if __name__=='__main__':
    audit=json.loads(Path(__file__).with_name('AUDIT_D.json').read_text())
    result=selftest(audit)
    print(json.dumps(result,indent=2,ensure_ascii=False))
    if len(sys.argv)>1: Path(sys.argv[1]).write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
