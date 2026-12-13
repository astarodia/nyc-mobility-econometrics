"""Reproduce V3 audit and figures from the original R output and daily data.
Run: python Codigo/auditoria_v3.py
This does not modify the Power BI model snapshot.
"""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import norm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
out=Path(__file__).resolve().parents[1]
# Independently reconstruct all original regression rows from the archived data.
b=pd.read_csv(out/'Resultados/base_diaria.csv',parse_dates=['date']); c=pd.read_csv(out/'Resultados/coeficientes.csv'); r=pd.read_csv(out/'Resultados/residuos.csv',parse_dates=['date']); h=pd.read_csv(out/'Data/festivos.csv',parse_dates=['date']); N=len(b)
assert N==1400 and b.date.equals(r.date) and (b.date.diff().dropna().dt.days==1).all()
Y={'Metro':np.log(b['count.Subway'].to_numpy()),'Bus':np.log(b['count.Bus'].to_numpy())};Y['Metro/Bus']=Y['Metro']-Y['Bus']
extra=b.date.dt.strftime('%m-%d').isin(['12-24','12-31'])|b.date.isin(h.loc[h.name=='Thanksgiving Day','date']+pd.Timedelta(days=1)); checks=[]; resids={}
for _,rr in c.iterrows():
 model=rr.model;mask=np.ones(N,dtype=bool); threshold=5 if model=='Umbral 5 mm' else 15 if model=='Umbral 15 mm' else 10
 if model=='Sin nieve ni vísperas':mask=((b.SNOW==0)&~extra).to_numpy()
 if model=='Sin precipitación máxima':mask=(b.PRCP<b.PRCP.max()).to_numpy()
 z=b.loc[mask]; light=((z.PRCP>=1)&(z.PRCP<threshold)).to_numpy();heavy=(z.PRCP>=threshold).to_numpy(); t=((z.TMIN+z.TMAX)/2-15)/10
 parts=[np.ones(len(z)),light,heavy]
 if model!='Sin controles':
  parts += [z.holiday,t,t*t]
  if model!='Sin nieve ni vísperas':parts += [(z.SNOW>0)]
  parts += [pd.get_dummies(z.dow,drop_first=True).to_numpy(),pd.get_dummies(z.month,drop_first=True).to_numpy()]
 if model=='Interacción':parts += [light*z.weekend,heavy*z.weekend]
 X=np.column_stack(parts).astype(float);y=Y[rr.outcome][mask]; q,R=np.linalg.qr(X,mode='reduced'); influence=np.linalg.solve(R,q.T);beta=influence@y;e=y-X@beta
 contrast=np.zeros(X.shape[1]);
 if rr.contrast=='light':contrast[1]=1
 elif rr.contrast=='heavy_diff_weekend':contrast[-1]=1
 else:
  contrast[2]=1
  if rr.contrast=='heavy_weekend':contrast[-1]=1
 est=contrast@beta; psi=np.zeros(N);psi[mask]=(contrast@influence)*e;lag=14 if model=='HAC 14' else 28 if model=='HAC 28' else 7
 se=np.sqrt((psi@psi+sum(2*(1-l/(lag+1))*(psi[l:]@psi[:-l]) for l in range(1,lag+1)))*len(z)/(len(z)-X.shape[1])); lo,hi=100*np.expm1([est-norm.ppf(.975)*se,est+norm.ppf(.975)*se]);pct=100*np.expm1(est);pv=2*norm.sf(abs(est/se));r2=1-e@e/((y-y.mean())@(y-y.mean()))
 dif=np.array([est-rr.log_beta,se-rr.se,pct-rr.pct,lo-rr.low,hi-rr.high,pv-rr.p,r2-rr.r2]);assert max(abs(dif))<1e-8,(rr.model,rr.outcome,rr.contrast,dif);assert len(z)==rr.n
 checks.append([rr.model,rr.outcome,rr.contrast,est,se,pct,lo,hi,pv,len(z),r2,max(abs(dif))]);
 if model=='Principal':resids[rr.outcome]=e
assert np.max(abs(resids['Metro']-r.metro))<1e-9 and np.max(abs(resids['Bus']-r.bus))<1e-9
pd.DataFrame(checks,columns=['model','outcome','contrast','log_beta','se','pct','low','high','p','n','r2','max_abs_difference']).to_csv(out/'Resultados/auditoria_v3.csv',index=False)
# ACF uses conventional demeaned residual series with a common lag-zero denominator.
acf=pd.DataFrame({'Lag (days)':np.arange(1,29)})
for name,col in [('Subway ACF','metro'),('Bus ACF','bus')]:
 x=r[col].to_numpy();x=x-x.mean();acf[name]=[x[l:]@x[:-l]/(x@x) for l in acf['Lag (days)']]
acf.to_csv(out/'Resultados/residual_acf.csv',index=False)

# Derive plotting data directly from R's main coefficient CSV.
M=c[c.model=='Principal'].copy()
M['Mode']=M.outcome.map({'Metro':'Subway','Bus':'Bus','Metro/Bus':'Subway / bus'})
M['Contrast']=M.contrast.map({'light':'Moderate vs dry','heavy':'High vs dry'})
M['Estimate']=M.pct/100
M['Lower 95']=M.low/100
M['Upper 95']=M.high/100
# Reproducible forest plot for fixed results, packaged as a registered local image and in README.
figdir=out/'figures';figdir.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.edgecolor':'#b7c3cc','text.color':'#173A59','axes.labelcolor':'#173A59','xtick.color':'#475569','ytick.color':'#173A59'})
fig,ax=plt.subplots(figsize=(10.1,4.2),dpi=190);fig.patch.set_facecolor('white');ax.set_facecolor('white')
labels=[]; ys=[]
for i,mode in enumerate(['Subway','Bus','Subway / bus']):
 for k,contrast in enumerate(['Moderate vs dry','High vs dry']):
  v=M[(M.Mode==mode)&(M.Contrast==contrast)].iloc[0]; yy=5.5-i*2-k*.72; color=['#168496','#173A59'][k]
  ax.errorbar(v.Estimate*100,yy,xerr=[[100*(v.Estimate-v['Lower 95'])],[100*(v['Upper 95']-v.Estimate)]],fmt='o',color=color,ecolor=color,capsize=3,lw=2,markersize=6)
  labels.append(f'{mode} · {"Moderate" if k==0 else "High"}');ys.append(yy)
  ax.text(4.4,yy,f'{100*v.Estimate:+.2f}%',ha='left',va='center',fontsize=10,color=color,fontweight='bold')
ax.set_yticks(ys,labels);ax.tick_params(axis='y',length=0,pad=7);ax.set_xlim(-14,7);ax.set_ylim(.2,6.05);ax.set_xticks([-12,-8,-4,0,4]);ax.xaxis.set_major_formatter(PercentFormatter(100,decimals=0));ax.axvline(0,color='#8496a5',lw=1.2,ls='--');ax.grid(axis='x',alpha=.18);ax.set_axisbelow(True);ax.set_xlabel('Adjusted difference relative to dry days');fig.text(.035,.95,'Adjusted estimates and 95% confidence intervals',fontsize=15,fontweight='bold');fig.text(.035,.895,'Log-linear OLS · Newey–West HAC (7 calendar lags) · fixed R output',fontsize=10,color='#475569');fig.subplots_adjust(left=.25,right=.97,top=.83,bottom=.17);fig.savefig(figdir/'coefficient-forest.png',dpi=190);plt.close(fig)
fig,ax=plt.subplots(figsize=(9,3.4),dpi=180);ax.axhline(0,color='#8496a5',lw=1);ax.plot(acf['Lag (days)'],acf['Subway ACF'],label='Subway',color='#173A59',marker='o',ms=3);ax.plot(acf['Lag (days)'],acf['Bus ACF'],label='Bus',color='#168496',marker='o',ms=3);ax.set_xlabel('Lag (calendar days)');ax.set_ylabel('Residual ACF');ax.set_xticks([1,7,14,21,28]);ax.grid(alpha=.15);ax.legend(frameon=False,ncol=2);ax.set_title('In-sample residual autocorrelation',loc='left',fontweight='bold');fig.tight_layout();fig.savefig(figdir/'residual-acf.png');plt.close(fig)

print(f'PASS: {len(checks)} regression contrasts, max absolute discrepancy {max(x[-1] for x in checks):.3g}; 2 residual series; 28 ACF lags per mode.')
