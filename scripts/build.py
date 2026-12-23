import pandas as pd, json, sys, numpy as np
d=pd.read_csv('../data/y2026.csv',dtype=str); p=pd.read_csv('../data/y2025.csv',dtype=str)
for x in (d,p):
    x['c']=pd.to_datetime(x.createddate).dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None)
    x['cl']=pd.to_datetime(x.closeddate).dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None)
d=d[d.c>='2026-01-01']; p=p[(p.c>='2025-01-01')&(p.c<'2026-01-01')]
end=d.c.max(); cut=end.replace(year=2025)
o={}
o['total']=len(d); o['last']=str(end.date()); o['types']=int(d.type.nunique())
o['prev_same']=int((p.c<=cut).sum()); o['prev_total']=len(p); o['dups']=int((d.duplicate_request=='true').sum())
o['daily']=d.c.dt.strftime('%Y-%m-%d').value_counts().sort_index().to_dict()
# per day: top three request types and the busiest neighborhood, for the interactive calendar
dd=d.assign(day=d.c.dt.strftime('%Y-%m-%d'))
dn=dd[dd.planningneighborhood!='UNKNOWN']
o['daytop']={k:[[t,int(v)] for t,v in g.value_counts().head(3).items()] for k,g in dd.groupby('day').type}
o['dayhood']={k:[g.value_counts().index[0],int(g.value_counts().iloc[0])] for k,g in dn.groupby('day').planningneighborhood}
o['top']=[[k,int(v)] for k,v in d.type.value_counts().head(10).items()]
o['dept']=[[k,int(v)] for k,v in d.department.value_counts().head(6).items()]
ser={'Pothole Issue':'Potholes','Street Snow Plowing Request':'Snow plowing','High Grass/Weeds':'High grass','Rodent Control Issue':'Rodents','Excessive Noise':'Noise','Leaves / Lawn Debris':'Leaves & yard debris'}
o['season']=[[lab,[int(((d.type==t)&(d.c.dt.month==m)).sum()) for m in range(1,13)]] for t,lab in ser.items()]
o['hour']=[int(v) for v in d.c.dt.hour.value_counts().reindex(range(24),fill_value=0)]
o['dow']=[int(v) for v in d.c.dt.dayofweek.value_counts().reindex(range(7),fill_value=0)]
d['h']=(d.cl-d.c).dt.total_seconds()/3600
o['median_h']=float(d.h.median()); o['closed']=float(d.cl.notna().mean())
r=d.groupby('type').agg(n=('h','size'),med=('h','median'),closed=('cl',lambda s:s.notna().mean())); r=r[r.n>=500]
o['fast']=[[k,int(a.n),float(a.med)] for k,a in r.sort_values('med').head(5).iterrows()]
o['slow']=[[k,int(a.n),float(a.med),float(a.closed)] for k,a in r.sort_values('med').tail(5)[::-1].iterrows()]
o['open']=[[k,int(a.n),float(a.closed)] for k,a in r.sort_values('closed').head(4).iterrows()]
t25=p[p.c<=cut].type.value_counts(); t26=d.type.value_counts()
pick=['Street Snow Plowing Request','Tree Planting Request','City Parks Issue','Signal Out or Flashing','Report Flooding','Street Salting Request','Trash Ordinance Violation','Buffalo Water Testing Request','Homeless Concern (Quality of Life Issue)']
o['change']=[[k,int(t25.get(k,0)),int(t26.get(k,0))] for k in pick]
lt=['Missed Pickup; 2 Piece Large Trash','Missed Pickup; 3 Piece Large Trash']
o['largetrash']=[int(t25.reindex(lt).fillna(0).sum()),int(t26.reindex(lt).fillna(0).sum())]
o['district']=[[k.title(),int(v)] for k,v in d[d.council_district!='UNKNOWN'].council_district.value_counts().items()]
# signatures, excluding placeholder park addresses
q=d[~d.reportedlocation.isin(['378 Massachusetts','387 Massachusetts Ave'])]
tot=q.type.value_counts()/len(q); sig=[]
for nb in q.planningneighborhood.value_counts().head(24).index:
    x=q[q.planningneighborhood==nb]; s=x.type.value_counts(); rr=((s/len(x))/tot.reindex(s.index))[s>=40].sort_values()
    sig.append([nb,len(x),rr.index[-1],round(float(rr.iloc[-1]),1),int(s[rr.index[-1]])])
o['sig']=sig
o['nbhd']=[[k,int(v)] for k,v in d.planningneighborhood.value_counts().head(5).items()]
# map grid
la=pd.to_numeric(d.latitude,errors='coerce'); lo=pd.to_numeric(d.longitude,errors='coerce')
m=la.between(42.82,42.97)&lo.between(-78.92,-78.79)
step=0.0025
g=pd.DataFrame({'y':((la[m]-42.82)/step).astype(int),'x':((lo[m]+78.92)/(step/0.733)).astype(int)}).value_counts()
o['grid']=[[int(a),int(b),int(c)] for (a,b),c in g.items()]
o['storm']={'jan2629':int(d.c.dt.strftime('%Y-%m-%d').between('2026-01-26','2026-01-29').sum()),
 'jan29plow':int(((d.c.dt.strftime('%Y-%m-%d')=='2026-01-29')&(d.type=='Street Snow Plowing Request')).sum()),
 'mar11flood':int(((d.c.dt.strftime('%Y-%m-%d')=='2026-03-11')&(d.type=='Report Flooding')).sum()),
 'sep3':int((d.type=='Weather Emergency Trash Pick Up - 9/3/2026 Event').sum()),
 'plow25':int(t25.get('Street Snow Plowing Request',0)),'plow26':int(t26.get('Street Snow Plowing Request',0))}
t=d.c.dt.hour*60+d.c.dt.minute; wd=d.c.dt.dayofweek<5; biz=wd&(t>=510)&(t<990)
ta=d[biz].type.value_counts(normalize=True); tb=d[~biz].type.value_counts(normalize=True); tn=d[~biz].type.value_counts()
o['office']={'share':float(biz.mean()),'off_n':int((~biz).sum()),'half':[int(v) for v in (t[wd]//30).value_counts().reindex(range(48),fill_value=0)],
 'off_top':[[k,int(v)] for k,v in tn.head(3).items()],'noise_x':round(float(tb['Excessive Noise']/ta['Excessive Noise']),1),'noise_n':int(tn['Excessive Noise'])}
json.dump(o,open('../data/wrapped.json','w'))
print({k:v for k,v in o.items() if k not in('daily','grid','sig')}); print(o['sig']); print(len(o['grid']),max(c for *_,c in o['grid']))
