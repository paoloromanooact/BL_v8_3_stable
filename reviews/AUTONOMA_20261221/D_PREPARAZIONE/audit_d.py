#!/usr/bin/env python3
"""Audit preparatorio D, sola lettura dei dati locali; controlli numerici su modello sintetico.
Non stima parametri, non calcola statistiche di quenching sui dati osservati.
"""
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.signal import find_peaks

MWO = Path('/home/gianluca/MWO-HMI-MDI-Polar-Flux-Signed-Sunspots')
INPUTS = {
    'signed': 'results/MWO/DATA/SIGNED_CR_FINAL_AND_AUDIT_ALTERNATIVE.csv',
    'hemi': 'results/calibration/HEMISPHERIC_SERIES_BY_CR.csv',
    'faculae': 'results/calibration/F2_FACULAE_ANNUAL.csv',
    'faculae_cal': 'results/calibration/F2_FACULAE_CALIBRATION.csv',
    'composite': 'results/calibration/POLOIDAL_SERIES_FOR_SINDY_BY_CR.csv',
    'coefficients': 'results/calibration/CALIBRATION_COEFFICIENTS_HMI_SCALE.csv',
    'alternatives': 'results/calibration/ALTERNATIVE_PROXIES_BY_CR.csv',
    'aq_previous': 'results/sindy/S25/S25_POSTERIOR_SUMMARY.csv',
}
CR_START, CR_COMPOSITE, CR_END = 275, 1516, 2312


def time_of_cr(cr):
    return 2000.0 + (2398167.329 + 27.2753*(np.asarray(cr)-0.5) - 2451545.0)/365.25


def calendar_year(cr):
    jd=2398167.329+27.2753*(np.asarray(cr)-0.5)
    return pd.to_datetime(jd-2440587.5,unit='D',origin='unix').year


def coverage():
    signed = pd.read_csv(MWO/INPUTS['signed'],usecols=['cr','SIGNED_CR_FINAL','n_daily_valid'])
    s=signed[signed.cr.between(CR_START,CR_END)].copy()
    assert s.cr.is_unique and np.array_equal(s.cr,np.arange(CR_START,CR_END+1))
    assert s.SIGNED_CR_FINAL.notna().all()
    hemi=pd.read_csv(MWO/INPUTS['hemi'],usecols=['cr','b_N_source','b_S_source'])
    assert hemi.cr.min()==CR_START and hemi.cr.max()==CR_END
    p=pd.read_csv(MWO/INPUTS['composite'],usecols=['cr','latitude_deg','source','instrument','poloidal_hmi_scale_1e22Mx','calib_rel_uncertainty','fill_abs_uncertainty_1e22Mx'])
    p=p[p.latitude_deg.eq(60)&p.cr.between(CR_COMPOSITE,CR_END)].copy()
    assert p.cr.is_unique and len(p)==CR_END-CR_COMPOSITE+1
    p_ok=p[p.source.ne('interpolated')&p.poloidal_hmi_scale_1e22Mx.notna()].copy()
    fac=pd.read_csv(MWO/INPUTS['faculae'],usecols=['year','t','F_se','a_fac_1e22Mx','a_fac_uncertainty_1e22Mx'])
    fac=fac[(fac.t<time_of_cr(CR_COMPOSITE))&fac.a_fac_1e22Mx.notna()].copy()
    assert fac.year.is_unique and fac.F_se.notna().all()
    coef=pd.read_csv(MWO/INPUTS['faculae_cal']).set_index('statistic').value
    k=float(coef['k_F_1e22Mx_per_count']); sk=float(coef['sigma_k']); scat=float(coef['s_res_1e22Mx'])
    # Verifica della decomposizione esterna; nessun confronto fra proxy.
    independent=np.hypot(k*fac.F_se,scat)
    common=fac.a_fac_1e22Mx.abs()*sk/k
    assert np.allclose(np.hypot(independent,common),fac.a_fac_uncertainty_1e22Mx,rtol=1e-12)
    alt=pd.read_csv(MWO/INPUTS['alternatives'],usecols=['cr','toroidal_GN_extended','toroidal_area'])
    alt=alt[alt.cr.between(CR_START,CR_END)]
    cal=pd.read_csv(MWO/INPUTS['coefficients'])
    cal=cal[cal.latitude_deg.eq(60)]
    rel={f'{r.instrument}_{int(r.block)}':float(r.total_rel) for r in cal.itertuples()}
    year_b=calendar_year(s.cr); year_a=calendar_year(p_ok.cr)
    return dict(cr_window=[int(s.cr.min()),int(s.cr.max())],julian_year_window=time_of_cr([CR_START,CR_END]).tolist(),
                b_cr_count=len(s), b_annual_count=len(set(year_b)),
                b_min_daily_valid=int(s.n_daily_valid.min()), b_cr_with_fewer_than_27_daily_values=int((s.n_daily_valid<27).sum()),
                facular_observations=len(fac), facular_missing_years=sorted(set(range(int(fac.year.min()),int(fac.year.max())+1))-set(fac.year)), facular_year_window=[int(fac.year.min()),int(fac.year.max())],
                magnetograph_cr_count=len(p_ok), omitted_interpolated=int(p.source.eq('interpolated').sum()),
                magnetograph_source_counts={str(k):int(v) for k,v in p_ok.source.value_counts().items()},
                magnetograph_instrument_counts={str(k):int(v) for k,v in p_ok.instrument.fillna('missing').value_counts().items()},
                a_observations=len(p_ok)+len(fac), a_annual_count=len(set(year_a)|set(fac.year)),
                a_observation_window=[float(fac.t.min()),float(time_of_cr(p_ok.cr.max()))],
                alt_gn_available=int(alt.toroidal_GN_extended.notna().sum()), alt_area_available=int(alt.toroidal_area.notna().sum()),
                facular_uncertainty=dict(k=k,sigma_k=sk,relative_shared=sk/k,s_res=scat,
                                         independent_sigma_range=[float(independent.min()),float(independent.max())]),
                magnetograph_external_relative_errors=rel)


def synthetic():
    prev=pd.read_csv(MWO/INPUTS['aq_previous'])
    p=dict(zip(prev[prev.model.eq('M-AQ')].parameter,prev[prev.model.eq('M-AQ')]['median']))
    k,mu,W,B0,lam=[float(p[x]) for x in ('k','mu','Omega','B0','lam')]
    q=1/B0**2
    # A tau=0 la deriva deve coincidere con quella congelata S25, ammendamento A1.
    b=np.linspace(-20,20,11); a=np.linspace(-4,4,11)
    ref=-k*b+mu*a/(1+b*b/B0**2)-lam*a
    new=-k*b+(mu/(1+q*b*b)-lam)*a
    assert np.max(abs(ref-new))<1e-14
    # Equivalenza del denominatore lungo una sinusoide a ampiezza/frequenza fisse.
    A,omega,tau=12.,2*np.pi/22,2.
    t=np.linspace(0,22,1000); b=A*np.sin(omega*t); v=A*omega*np.cos(omega*t)
    C=1+q*tau*tau*omega*omega*A*A
    q_equiv=q*(1-tau*tau*omega*omega)/C; mu_equiv=mu/C
    diff=np.max(abs(mu/(1+q*b*b+q*tau*tau*v*v)-mu_equiv/(1+q_equiv*b*b)))
    assert diff<1e-14 and q_equiv>0
    rows=[]
    def trajectory(tau,maxstep,mu_=mu,lam_=lam,q_=q,initial=5.):
        def rhs(_,z):
            b,v=z
            return v,-k*W*b+(mu_/(1+q_*(b*b+tau*tau*v*v))-lam_)*v
        # Dipolo implicito a=v/Omega. Campionamento fine solo su dati sintetici.
        t=np.arange(0,600.001,.05)
        sol=solve_ivp(rhs,(0,600),[initial,0.],t_eval=t,method='DOP853',rtol=1e-10,atol=1e-12,max_step=maxstep)
        assert sol.success and np.isfinite(sol.y).all()
        peaks,_=find_peaks(sol.y[0]); peaks=peaks[t[peaks]>=400]
        assert len(peaks)>=5
        return float(np.mean(sol.y[0,peaks])),float(np.mean(np.diff(t[peaks])))
    for tau in [0,.5,1,2,3,5]:
        amplitude,period=trajectory(tau,.25); a2,p2=trajectory(tau,.125)
        assert abs(amplitude-a2)<.01 and abs(period-p2)<.02
        b_ref,v_ref=10.,3.
        delta=(q*tau*tau*v_ref*v_ref)/(1+q*b_ref*b_ref+q*tau*tau*v_ref*v_ref)
        rows.append(dict(tau_yr=tau,amplitude=amplitude,period_yr=period,delta_at_ref=delta,
                         step_check_abs_amplitude=abs(amplitude-a2),step_check_abs_period=abs(period-p2)))
    matched=[]
    for anchor,mu_,lam_ in [('S25_median',mu,lam),('higher_gain_synthetic',.45,.20)]:
        for tau in [0,1,2,3,5]:
            amp,period=trajectory(tau,.25,mu_,lam_)
            scale=12/amp; q_match=q/scale**2
            amp2,p2=trajectory(tau,.25,mu_,lam_,q_match,initial=5*scale)
            assert abs(amp2-12)<.001 and abs(p2-period)<.02
            delta=q_match*tau*tau*9/(1+q_match*100+q_match*tau*tau*9)
            matched.append(dict(anchor=anchor,mu=mu_,lam=lam_,tau_yr=tau,q=q_match,amplitude=amp2,
                                period_yr=p2,delta_at_ref=delta))
    return dict(previous_S25_median={x:float(p[x]) for x in ('k','mu','Omega','sigma','B0','lam')},
                q=q,harmonic_identity_max_abs=diff,exact_harmonic_equivalent_q=q_equiv,
                exact_harmonic_equivalent_mu=mu_equiv,reference_b=10.,reference_v=3.,
                tau_for_reference_20pct=float(np.sqrt((1+q*100)*.2/(.8*q*9))),cycles=rows,matched_amplitude_scenarios=matched)


def main():
    report=dict(status='Solo metadati e simulazioni deterministiche di prova; nessun fit osservativo',
                sha256={k:hashlib.sha256((MWO/v).read_bytes()).hexdigest() for k,v in INPUTS.items()},
                coverage=coverage(),synthetic=synthetic())
    print(json.dumps(report,indent=2,ensure_ascii=False))
    if len(sys.argv)>1:
        Path(sys.argv[1]).write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')

if __name__=='__main__':
    main()
