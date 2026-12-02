import json,os,sys,urllib.request,urllib.error
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
F="abcdefgh"
R=[i//4 for i in range(32)]
C=[(i%4)*2+R[i]%2 for i in range(32)]
S=[[-1]*4 for _ in range(32)]
J=[[-1]*4 for _ in range(32)]
M=[[0]*32 for _ in range(32)]
for i in range(32):
 for d,(a,b) in enumerate(((1,-1),(1,1),(-1,-1),(-1,1))):
  r,f=R[i]+a,C[i]+b
  if 0<=r<8 and 0<=f<8:
   S[i][d]=r*4+(f-r%2)//2
   r2,f2=r+a,f+b
   if 0<=r2<8 and 0<=f2<8:
    t=r2*4+(f2-r2%2)//2;J[i][d]=t;M[i][t]=S[i][d]
PM=[100+6*R[i]+(4 if i in(13,14,17,18) else 0) for i in range(32)]
PK=[300+(4 if i in(13,14,17,18) else 0) for i in range(32)]
def ev(b):
 s=0
 for i,p in enumerate(b):
  if p==1:s+=PM[i]
  elif p==2:s+=PK[i]
  elif p==-1:s-=PM[31-i]
  elif p==-2:s-=PK[31-i]
 return s
def cap(b,s,side,path,out):
 p=b[s]
 for d in range(4):
  if p==1 and d>1:continue
  if p==-1 and d<2:continue
  m=S[s][d];t=J[s][d]
  if m<0 or t<0 or b[t] or not b[m] or b[m]*side>0:continue
  q=b[m];b[m]=0;b[s]=0;b[t]=p
  if(side>0 and t>27)or(side<0 and t<4):out.append(path+[t])
  else:
   n=len(out);cap(b,t,side,path+[t],out)
   if len(out)==n:out.append(path+[t])
  b[m]=q;b[s]=p;b[t]=0
def gen(b,side):
 cp=[];mv=[]
 for s in range(32):
  p=b[s]
  if p*side<=0:continue
  n=len(cp);cap(b,s,side,[s],cp)
  if len(cp)==n:
   for d in range(4):
    if p==1 and d>1:continue
    if p==-1 and d<2:continue
    t=S[s][d]
    if t>=0 and not b[t]:mv.append([s,t])
 return cp or mv
def app(b,path):
 s=path[0];o=b[s];b[s]=0;cs=[]
 for a,c in zip(path,path[1:]):
  if abs(R[c]-R[a])==2:
   m=M[a][c];cs.append((m,b[m]));b[m]=0
 p=o;e=path[-1]
 if o==1 and e>27:p=2
 elif o==-1 and e<4:p=-2
 b[e]=p
 return o,cs
def und(b,path,o,cs):
 b[path[-1]]=0
 for m,q in cs:b[m]=q
 b[path[0]]=o
class X(Exception):pass
TT={}
N=0
NM=25000
def srch(b,side,dep,al,be,ply):
 global N
 N+=1
 if N>NM:raise X
 mv=gen(b,side)
 if not mv:return -9999+ply
 if dep<=0:
  st=side*ev(b)
  if st>=be:return be
  if st>al:al=st
  if dep<=-8:return al
  if abs(R[mv[0][1]]-R[mv[0][0]])!=2:return al
 ao=al
 k=(tuple(b),side)
 e=TT.get(k)
 bm=None
 if e and e[0]>=dep:
  _,fl,sc,bm=e
  if fl==0:return sc
  if fl==1 and sc>=be:return be
  if fl==2 and sc<=al:return al
 mv.sort(key=lambda m:-len(m))
 if bm:
  try:
   i=mv.index(bm);mv[0],mv[i]=mv[i],mv[0]
  except ValueError:pass
 best=al if dep<=0 else -99999
 bb=None
 for m in mv:
  o,cs=app(b,m)
  sc=-srch(b,-side,dep-1,-be,-al,ply+1)
  und(b,m,o,cs)
  if sc>best:best=sc;bb=m
  if sc>al:al=sc
  if al>=be:break
 fl=0 if best>ao and best<be else(1 if best>=be else 2)
 TT[k]=(dep,fl,best,bb)
 return best
def choose(b,side):
 mv=gen(b,side)
 if len(mv)==1:return mv[0]
 global N
 if len(TT)>200000:TT.clear()
 N=0;best=mv[0]
 for d in(2,4,6,8,10):
  try:srch(b,side,d,-99999,99999,0)
  except X:break
  bm=TT.get((tuple(b),side),(0,0,0,0))[3]
  if bm:best=bm
 return best
def post(p,body):
 q=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(q)as r:return json.load(r)
 except urllib.error.HTTPError as e:sys.exit(f"{p}: HTTP {e.code} {e.read().decode(errors='replace')}")
MP={46:0,98:1,66:2,119:-1,87:-2}
def board_of(pos):
 return[MP[ord(c)]for c in pos.split()[0]]
def nm(path):return"".join(F[C[i]]+str(R[i]+1)for i in path)
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  b=board_of(g["position"]);side=1 if g["position"].split()[1]=="b" else-1
  mv=choose(b,side)
  m=nm(mv)
  if m not in g["legal_moves"]:
   print("WARN fallback",m,g["legal_moves"][:3],file=sys.stderr);m=g["legal_moves"][0]
  g=post("/move",{"game":g["game"],"move":m})
 print(f"game {g['game']}: {g['outcome']} by {g['reason']}",file=sys.stderr)
print(f"done: {g.get('wins')} won, {g.get('draws')} drawn, {g.get('losses')} lost",file=sys.stderr)
