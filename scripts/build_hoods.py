# Per-neighborhood numbers for the v2 page. Run from scripts/: python3 build_hoods.py
import pandas as pd, json
d=pd.read_csv('../data/y2026.csv',dtype=str)
for c,o in (('createddate','c'),('closeddate','cl')):
    d[o]=pd.to_datetime(d[c]).dt.tz_localize('UTC').dt.tz_convert('America/New_York').dt.tz_localize(None)
d=d[d.c>='2026-01-01']; d['h']=(d.cl-d.c).dt.total_seconds()/3600
PLACEHOLDER=['378 Massachusetts','387 Massachusetts Ave']
q=d[~d.reportedlocation.isin(PLACEHOLDER)]; tot=q.type.value_counts()/len(q)
vc=d.planningneighborhood.value_counts(); vc=vc[(vc>=300)&(vc.index!='UNKNOWN')]
hoods=[]
for rank,(nb,n) in enumerate(vc.items(),1):
    x=d[d.planningneighborhood==nb]; t=x.type.value_counts(); day=x.c.dt.strftime('%Y-%m-%d').value_counts()
    y=q[q.planningneighborhood==nb]; s=y.type.value_counts(); r=((s/len(y))/tot.reindex(s.index))[s>=40].sort_values()
    sig=[r.index[-1],round(float(r.iloc[-1]),1),int(s[r.index[-1]])] if len(r) and r.iloc[-1]>=1.5 else None
    hoods.append({'name':nb,'n':int(n),'rank':rank,'top':[[k,int(v)] for k,v in t.head(3).items()],
      'day':[day.index[0],int(day.iloc[0])],'med':round(float(x.h.median())/24,1),'closed':round(float(x.cl.notna().mean()),3),
      'sig':sig,'district':x.council_district.mode().iat[0].title()})
tote=d[d.type=='Replacement Garbage Totes Request'].planningneighborhood.value_counts()
out={'hoods':hoods,'toteFans':[[k,int(v)] for k,v in tote.head(3).items()],'beforeNoon':round(float((d.c.dt.hour<12).mean()),3)}
json.dump(out,open('../data/hoods.json','w'))
print(len(hoods),out['toteFans'],out['beforeNoon']); print(hoods[0]); print(hoods[-1]); print(sum(1 for h in hoods if not h['sig']))
print(sorted(set(t for h in hoods for t,_ in h['top'])|set(h['sig'][0] for h in hoods if h['sig'])))
