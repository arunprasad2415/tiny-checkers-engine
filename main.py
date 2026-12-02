import json,os
from urllib.request import Request,urlopen
U=os.environ['MAKEFUN_ENV_URL']
B,W,E=98,119,46
D=[(1,0),(1,1),(-1,0),(-1,1)]
def _n(r,f,dr,dj):
    r2=r+dr;f2=f+(r&1)-dj
    return 4*r2+f2 if 0<=r2<8 and 0<=f2<4 else -1
ST=[];JP=[]
for i in range(32):
    r,f=divmod(i,4);s=[];p=[]
    for dr,dj in D:
        j=_n(r,f,dr,dj)
        if j>=0:
            s.append((dr,dj,j));k=_n(r+dr,f+(r&1)-dj,dr,dj)
            if k>=0:p.append((dr,dj,j,k))
    ST.append(s);JP.append(p)
NM=[('aceg' if r%2==0 else 'bdfh')[f]+str(r+1) for r in range(8) for f in range(4)]
def cp(b,i,pc,op,fw,p):
    o=[]
    for dr,dj,j,q in JP[i]:
        if (pc<90 or dr==fw) and (b[j]&223)==op and b[q]==E:
            nb=bytearray(b);nb[i]=E;nb[j]=E
            p2=None if p is None else p+[q]
            if (pc==B and q>27) or (pc==W and q<4):
                nb[q]=66 if pc==B else 87;o.append((p2,nb))
            else:
                nb[q]=pc;z=cp(nb,q,pc,op,fw,p2)
                o+=z if z else [(p2,nb)]
    return o
def gen(b,s,pth=0):
    fw=1 if s==B else -1;op=87 if s==B else 66;C=[];S=[]
    for i in range(32):
        c=b[i]
        if c!=s and c!=s-32:continue
        z=cp(b,i,c,op,fw,[i] if pth else None)
        if z:C+=z
        else:
            for dr,dj,j in ST[i]:
                if (c<90 or dr==fw) and b[j]==E:
                    nb=bytearray(b);nb[i]=E;nb[j]=c
                    if c==B and j>27:nb[j]=66
                    elif c==W and j<4:nb[j]=87
                    S.append(([i,j] if pth else None,nb))
    return C,S
RB=(0,1,3,6,10,14,18,0)
def ev(b):
    v=0;nb=0;nw=0;kb=0;kw=0
    for i in range(32):
        c=b[i];r=i>>2
        if c==B:v+=100+RB[r];nb+=1
        elif c==66:v+=160;nb+=1;kb+=1
        elif c==W:v-=100+RB[7-r];nw+=1
        elif c==87:v-=160;nw+=1;kw+=1
    if nb+nw<14:v+=(kb-kw)*10
    return v
NC=[0];BD=[15000];G=[0];T={}
class V(Exception):pass
def sr(b,s,d,a,be):
    NC[0]+=1
    if NC[0]>BD[0]:raise V
    k=bytes(b)+bytes([s]);e=T.get(k)
    if e and e[0]>=d:
        v=e[1]
        if e[2]==0 or (e[2]>0 and v>=be) or (e[2]<0 and v<=a):return v
    C,S=gen(b,s)
    if not C and not S:return -8000-d
    if d<1:
        if not C:return ev(b) if s==B else -ev(b)
        m=C
    else:m=C or S
    if d>2:m.sort(key=lambda x:(-len(x[1]),-ev(x[1]) if s==B else ev(x[1])))
    a0=a
    for p,nb in m:
        v=-sr(nb,W if s==B else B,d-1,-be,-a)
        if v>a:
            a=v
            if a>=be:break
    T[k]=(d,a,0 if a0<a<be else (1 if a>=be else -1))
    if len(T)>60000:T.clear()
    return a
def pick(b,s,m):
    if len(m)==1:return m[0][0]
    BD[0]=12000 if G[0]<12000000 else 2500
    best=m[0][0];o=list(m)
    for d in range(1,14):
        NC[0]=0
        try:
            v=-9999;c=None
            for p,nb in o:
                w=-sr(nb,W if s==B else B,d-1,-9999,9999)
                if c is None or w>v:v=w;c=p
            best=c
        except V:break
        for i in range(len(o)):
            if o[i][0]==c:
                o[0],o[i]=o[i],o[0];break
    G[0]+=NC[0]
    return best
def po(p,d):
    q=Request(U+p,json.dumps(d).encode(),{'Content-Type':'application/json'})
    return json.load(urlopen(q,timeout=25))
g=po('/game',{});n=0
while g.get('status')!='done' and n<6000:
    n+=1
    if g.get('status')=='over':
        g=po('/game',{});continue
    q=g['position'].split();b=bytearray(q[0].encode());s=B if q[1]=='b' else W
    C,S=gen(b,s,1);m=C or S
    if not m:break
    mv=''.join(NM[i] for i in pick(b,s,m))
    L=g.get('legal_moves') or []
    if L and mv not in L:mv=L[0]
    try:g=po('/move',{'game':g['game'],'move':mv})
    except Exception:g=po('/game',{})