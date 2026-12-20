import pandas as pd, json, sys
d=pd.read_csv(sys.argv[1]+'/y2026.csv',dtype=str); p=pd.read_csv(sys.argv[1]+'/y2025.csv',dtype=str)
for x in (d,p):
    x['c']=pd.to_datetime(x.createddate); x['cl']=pd.to_datetime(x.closeddate)
print('total',len(d),'dups',(d.duplicate_request=='true').sum())
p_same=p[p.c< '2025-12-19']; print('2025 total',len(p),'2025 thru dec18',len(p_same), '2026 thru dec18',(d.c<'2026-12-19').sum())
print(d.department.value_counts().head(12))
print(d.type.value_counts().head(25))
t25=p.type.value_counts(); t26=d.type.value_counts()
g=pd.DataFrame({'a':t25,'b':t26}).fillna(0); g['ch']=g.b-g.a; g['pct']=g.b/g.a.replace(0,float('nan'))-1
print(g[g.b>300].sort_values('pct').tail(10)); print(g[g.a>300].sort_values('pct').head(8))
m=d.c.dt.month.value_counts().sort_index(); print(m)
print(p.c.dt.month.value_counts().sort_index())
dd=d.c.dt.date.value_counts(); print(dd.head(8)); print(dd.tail(3))
for day in dd.head(4).index: print(day, d[d.c.dt.date==day].type.value_counts().head(4).to_dict())
print(d.c.dt.day_name().value_counts()); print(d.c.dt.hour.value_counts().sort_index().to_dict())
print(d.status.value_counts())
d['h']=(d.cl-d.c).dt.total_seconds()/86400
print('median days',d.h.median(), 'closed share',d.cl.notna().mean())
r=d.groupby('type').agg(n=('h','size'),med=('h','median'),closed=('cl',lambda s:s.notna().mean()))
print(r[r.n>500].sort_values('med'))
print(d.council_district.value_counts()); print(d.planningneighborhood.value_counts().head(12))
print(d.zip.value_counts().head(5))
print(d.reportedlocation.value_counts().head(10))
for loc in d.reportedlocation.value_counts().head(3).index: print(loc, d[d.reportedlocation==loc].type.value_counts().head(3).to_dict())
print(d.street.value_counts().head(8))
for nb in d.planningneighborhood.value_counts().head(35).index:
    s=d[d.planningneighborhood==nb].type.value_counts(); tot=d.type.value_counts()
    sh=(s/len(d[d.planningneighborhood==nb]))/(tot/len(d)); sh=sh[s>40].sort_values().tail(1)
    print(nb, sh.index[0], round(sh.iloc[0],1), int(s[sh.index[0]]))
# seasonal signatures
for t in d.type.value_counts().head(25).index:
    mm=d[d.type==t].c.dt.month.value_counts(); print(t,'peak month',mm.idxmax(), round(mm.max()/mm.sum(),2))
