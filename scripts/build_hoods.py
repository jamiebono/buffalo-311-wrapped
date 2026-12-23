# Per-neighborhood numbers for the v2 page. Run from scripts/: python3 build_hoods.py
import pandas as pd, json, numpy as np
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
    # versus the rest of the city (every request outside this neighborhood, so it isn't compared with itself)
    rr_=d[d.planningneighborhood!=nb]; rq=q[q.planningneighborhood!=nb]
    sx=s/len(y); sr=rq.type.value_counts()/len(rq)
    ratio=(sx/sr.reindex(sx.index)).dropna()
    more=ratio[s.reindex(ratio.index)>=40].sort_values(ascending=False).head(3)
    common=sr[sr>=0.01].index; less=(sx.reindex(common).fillna(0)/sr[common]).sort_values().head(3)
    # fix-time gap, split in two. mix: rate every closed request at the rest of the city's typical
    # time for its type, on both sides, and compare the geometric means (one yardstick; a median
    # here snaps to whichever single type sits in the middle). speed: each closed
    # request's time over that yardstick, median here vs median in the rest of the city.
    tm=rr_.groupby('type').h.median(); xc=x[x.h.notna()]; rc=rr_[rr_.h.notna()]
    xe=xc.type.map(tm); re_=rc.type.map(tm); ok=xe>0; rok=re_>0
    pace=float((xc.h[ok]/xe[ok]).median()/(rc.h[rok]/re_[rok]).median())
    hoods.append({'name':nb,'n':int(n),'rank':rank,'top':[[k,int(v)] for k,v in t.head(3).items()],
      'day':[day.index[0],int(day.iloc[0])],'med':round(float(x.h.median())/24,1),'closed':round(float(x.cl.notna().mean()),3),
      'sig':sig,'district':x.council_district.mode().iat[0].title(),
      'rest':{'med':round(float(rr_.h.median())/24,1),'closed':round(float(rr_.cl.notna().mean()),3),
              'share':round(float(n/len(d)),4)},
      # last value: share filed at the type's single busiest location here (the page shows the share, never the address)
      'more':[[k,round(float(v),1),int(s[k]),round(float(y[y.type==k].reportedlocation.value_counts(normalize=True).iloc[0]),2)] for k,v in more.items()],
      'less':[[k,round(float(v),2)] for k,v in less.items()],
      'mix':round(float(np.exp(np.log(xe[ok]).mean()-np.log(re_[rok]).mean())),2),'pace':round(pace,2)})
tote=d[d.type=='Replacement Garbage Totes Request'].planningneighborhood.value_counts()
out={'hoods':hoods,'toteFans':[[k,int(v)] for k,v in tote.head(3).items()],'beforeNoon':round(float((d.c.dt.hour<12).mean()),3)}
json.dump(out,open('../data/hoods.json','w'))
print(len(hoods),out['toteFans'],out['beforeNoon']); print(hoods[0]); print(hoods[-1]); print(sum(1 for h in hoods if not h['sig']))
print(sorted(set(t for h in hoods for t,_ in h['top'])|set(h['sig'][0] for h in hoods if h['sig'])))
