"""Independent QR least squares + scalar HAC audit. Run from the project root."""
import numpy as np, pandas as pd
from pathlib import Path
from scipy.linalg import solve_triangular
root=Path(__file__).resolve().parents[1]
d=pd.read_csv(root/'Resultados/base_diaria.csv',parse_dates=['date'])
r=pd.read_csv(root/'Resultados/coeficientes.csv')
w=pd.read_csv(root/'Data/noaa.csv',parse_dates=['DATE'])
m=pd.read_csv(root/'Data/mta.csv')
check=m.pivot(index='date',columns='mode',values='count')
assert d.shape[0]==len(check)==len(w)==1400
assert list(d['count.Subway'])==list(check.Subway)
assert list(d['count.Bus'])==list(check.Bus)
assert list(d.PRCP)==list(w.PRCP)
assert np.all(np.diff(d.date.to_numpy()).astype('timedelta64[D]').astype(int)==1)
t=((d.TMAX+d.TMIN)*.5-15)/10
x=np.column_stack([np.ones(len(d)),(d.rain=='light'),(d.rain=='heavy'),d.holiday,t,t**2,(d.SNOW>0),
                   pd.get_dummies(d.dow,drop_first=True).to_numpy(),
                   pd.get_dummies(d.month,drop_first=True).to_numpy()]).astype(float)
q,R=np.linalg.qr(x,mode='reduced')
influence=solve_triangular(R,q.T)
ys=np.log(d['count.Subway'].to_numpy())
yb=np.log(d['count.Bus'].to_numpy())
for label,y in [('Metro',ys),('Bus',yb),('Metro/Bus',ys-yb)]:
 b=influence@y; e=y-x@b
 for i,cat in [(1,'light'),(2,'heavy')]:
  psi=influence[i]*e
  var=psi@psi+sum(2*(1-l/8)*(psi[l:]@psi[:-l]) for l in range(1,8))
  se=(var*len(d)/(len(d)-x.shape[1]))**.5
  ref=r[(r.model=='Principal')&(r.outcome==label)&(r.contrast==cat)].iloc[0]
  assert abs(b[i]-ref.log_beta)<1e-10,(label,cat,b[i],ref.log_beta)
  assert abs(se-ref.se)<1e-10,(label,cat,se,ref.se)
print('6 coeficientes y 6 errores estándar HAC coinciden con R; 1.400 días cotejados.')

