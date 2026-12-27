import sys,io,re,time,collections,requests,threading
import pyarrow.parquet as pq, pyarrow as pa, pyarrow.compute as pc
from concurrent.futures import ThreadPoolExecutor
from shapely import from_wkb
B="https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/"
theme,typ,cols=sys.argv[1],sys.argv[2],sys.argv[3].split(',')
AREAS={'Shibuya':(139.692,35.652,139.712,35.668),'C1_Ginza':(139.755,35.655,139.785,35.690),'Odaiba_Rainbow':(139.750,35.615,139.795,35.645),'Daikoku':(139.670,35.455,139.690,35.470)}
W,S,E,N=139.66,35.45,139.80,35.70
loc=threading.local()
def ses():
    if not hasattr(loc,'s'): loc.s=requests.Session()
    return loc.s
class RF(io.RawIOBase):
    def __init__(s,k,n): s.k,s.n,s.p=k,n,0
    def readable(s):return True
    def seekable(s):return True
    def tell(s):return s.p
    def seek(s,o,w=0):
        s.p=o if w==0 else (s.p+o if w==1 else s.n+o); return s.p
    def read(s,n=-1):
        if n<0:n=s.n-s.p
        if n==0:return b''
        for a in range(4):
            try:
                r=ses().get(B+s.k,headers={'Range':f'bytes={s.p}-{s.p+n-1}'},timeout=30); r.raise_for_status(); break
            except Exception:
                if a==3: raise
                time.sleep(1)
        s.p+=len(r.content); return r.content
t=time.time(); keys=[];tok=''
while True:
    x=ses().get(B,params={'list-type':2,'prefix':f'release/2026-12-16.0/theme={theme}/type={typ}/',**({'continuation-token':tok} if tok else {})},timeout=30).text
    keys+=[(a,int(b)) for a,b in re.findall(r'<Key>(.*?)</Key>.*?<Size>(\d+)</Size>',x)]
    m=re.search(r'<NextContinuationToken>(.*?)<',x)
    if not m:break
    tok=m[1]
print(theme,typ,'files',len(keys),flush=True)
def scan(kn):
    f=pq.ParquetFile(RF(*kn)); md=f.metadata; ix={md.schema.column(i).path:i for i in range(md.num_columns)}
    out=[]
    for g in range(md.num_row_groups):
        r=md.row_group(g); st=lambda c:r.column(ix['bbox.'+c]).statistics
        if st('xmin').min<=E and st('xmax').max>=W and st('ymin').min<=N and st('ymax').max>=S: out.append((kn,g))
    return out
with ThreadPoolExecutor(24) as ex: hits=[h for l in ex.map(scan,keys) for h in l]
print('row groups',len(hits),round(time.time()-t),'s',flush=True)
def rd(h):
    tb=pq.ParquetFile(RF(*h[0])).read_row_group(h[1],columns=cols+['bbox','geometry'])
    b=tb['bbox'].combine_chunks(); f=lambda c:pc.struct_field(b,c)
    return tb.filter(pc.and_(pc.and_(pc.less(f('xmin'),E),pc.greater(f('xmax'),W)),pc.and_(pc.less(f('ymin'),N),pc.greater(f('ymax'),S))))
with ThreadPoolExecutor(8) as ex: T=pa.concat_tables(ex.map(rd,hits))
pq.write_table(T,f'{typ}.parquet')
rows=T.to_pylist()
for n,(w,s,e,no) in AREAS.items():
    R=[r for r in rows if r['bbox']['xmin']<e and r['bbox']['xmax']>w and r['bbox']['ymin']<no and r['bbox']['ymax']>s]
    if typ=='segment':
        R=[r for r in R if r['subtype']=='road']
        L=collections.Counter()
        for r in R:
            L[r['class']]+=from_wkb(r['geometry']).length*100
        print(n,len(R),'segmen; km(kasar):',{k:round(v,1) for k,v in L.most_common(8)})
    else:
        h=[r for r in R if r['height']]; fl=[r for r in R if r['num_floors']]
        print(n,len(R),'gedung; ada height',len(h),'; ada num_floors',len(fl))
    print('  sources',collections.Counter(x['dataset'] for r in R for x in r['sources']).most_common(4))
print('total',round(time.time()-t),'s')
