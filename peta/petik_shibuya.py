import pyarrow.parquet as pq, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, pickle; from shapely import from_wkb, affinity
from matplotlib import font_manager as fm; fp=fm.FontProperties(fname='/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf',size=7)
LA,LO=35.6595,139.7005; kx=111320*np.cos(np.radians(LA)); ky=110950; R=700
out={}
for f in('segment','building'):
    t=pq.read_table(f+'.parquet').to_pylist(); L=[]
    for r in t:
        b=r['bbox']
        if b['xmin']<LO+R/kx and b['xmax']>LO-R/kx and b['ymin']<LA+R/ky and b['ymax']>LA-R/ky:
            g=from_wkb(r['geometry']); g=affinity.affine_transform(g,[kx,0,0,ky,-LO*kx,-LA*ky]); n=(r['names'] or {}).get('primary') if r['names'] else None
            L.append(dict(g=g,n=n,**({'c':r['class'],'s':r['subtype'],'fl':[v for x in (r['road_flags'] or []) for v in x['values']]} if f=='segment' else {'h':r['height'],'fl':r['num_floors']})))
    out[f]=L; print(f,len(L))
pickle.dump(out,open('sby.pkl','wb'))
fig,ax=plt.subplots(figsize=(15,15))
for b in out['building']:
    for p in ([b['g']] if b['g'].geom_type=='Polygon' else b['g'].geoms): ax.fill(*p.exterior.xy,color='#ddd')
    if b['n'] and b['g'].area>900: ax.text(b['g'].centroid.x,b['g'].centroid.y,b['n'][:12],fontproperties=fp,color='#777',ha='center',clip_on=True)
W=dict(motorway='r',trunk='m',primary='orange',secondary='gold',tertiary='g',unclassified='b',residential='c')
seen={}
for s in out['segment']:
    if s['s']=='rail': ax.plot(*s['g'].xy,'k--',lw=.6); continue
    if s['c'] not in W: continue
    ax.plot(*s['g'].xy,color=W[s['c']],lw=2 if s['c'] not in('residential','unclassified') else 1)
    if s['n'] and s['g'].length>40 and seen.get(s['n'],0)<3: seen[s['n']]=seen.get(s['n'],0)+1; m=s['g'].interpolate(.5,True); ax.text(m.x,m.y,s['n'],fontproperties=fp,color='k',clip_on=True)
ax.set_xlim(-R,R);ax.set_ylim(-R,R);ax.set_aspect('equal');ax.grid(alpha=.3);ax.set_xticks(range(-700,701,100));ax.set_yticks(range(-700,701,100));plt.tight_layout();plt.savefig('sby.png',dpi=95)
