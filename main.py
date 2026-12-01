import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("MAKEFUN_ENV_URL is not set")
F="abcdefgh"
S=[-1]*128;J=[-1]*128
for q in range(32):
 r=q>>2;f=(q&3)*2+(r&1)
 for d in range(4):
  a=r+(1,1,-1,-1)[d];b=f+(-1,1,-1,1)[d]
  if 0<=a<8 and 0<=b<8:S[q*4+d]=a*4+(b>>1)
  a+=(1,1,-1,-1)[d];b+=(-1,1,-1,1)[d]
  if 0<=a<8 and 0<=b<8:J[q*4+d]=a*4+(b>>1)
CR=[(1<<28)|(1<<29)|(1<<30)|(1<<31),15]
P=[0,0,2,4,7,11,16,0]
M=[0]*32;K=[0]*32
for q in range(32):
 r=q>>2;f=(q&3)*2+(r&1)
 m=P[r]
 if 2<=r<=5 and 2<=f<=5:m+=3
 if f==0 or f==7:m-=1
 if r==0:m+=8 if f in(2,6) else 4 if f==4 else 0
 M[q]=m;K[q]=3*(min(f,7-f)+min(r,7-r))-6
BUD=6000;MATE=100000
TT={};N=[0];AB=[False];KL=[0]*256;HI=[0]*2048
def bits(m):
 while m:
  b=m&-m;yield b.bit_length()-1;m^=b
def gen(b,w,k,sd,ms):
 us=b if sd==0 else w;th=w if sd==0 else b;oc=b|w;cr=CR[sd];mf=0 if sd==0 else 2
 n=0
 for q in bits(us):
  kg=k>>q&1
  n=jmp(q,q,kg,0 if kg else mf,3 if kg else mf+1,oc^(1<<q),th,0,cr,ms,n)
 if n:return n
 for q in bits(us):
  kg=k>>q&1
  for d in range(0 if kg else mf,(3 if kg else mf+1)+1):
   t=S[q*4+d]
   if t>=0 and not oc>>t&1:ms.append(q|(t<<5)|((cr>>t&1)<<42));n+=1
 return n
def jmp(s0,q,kg,a,z,oc,th,tk,cr,ms,n):
 an=False
 for d in range(a,z+1):
  l=J[q*4+d]
  if l<0 or oc>>l&1:continue
  m=S[q*4+d]
  if not th>>m&1:continue
  an=True;t=tk|(1<<m)
  if not kg and cr>>l&1:ms.append(s0|(l<<5)|(t<<10)|(1<<42));n+=1
  else:n=jmp(s0,l,kg,a,z,oc^(1<<m),th^(1<<m),t,cr,ms,n)
 if not an and tk:ms.append(s0|(q<<5)|(tk<<10));n+=1
 return n
def ev(b,w,k,sd):
 m=0;p=0
 for q in bits(b):
  if k>>q&1:m+=175;p+=K[q]
  else:m+=100;p+=M[q]
 for q in bits(w):
  if k>>q&1:m-=175;p-=K[31-q]
  else:m-=100;p-=M[31-q]
 s=m+p+m*(24-b.bit_count()-w.bit_count())//96
 return s if sd==0 else -s
def mk(b,w,k,sd,f,t,c,cr):
 if sd==0:nb=b^(1<<f)|(1<<t);nw=w&~c
 else:nw=w^(1<<f)|(1<<t);nb=b&~c
 nk=k&~c
 if k>>f&1:nk^=(1<<f)|(1<<t)
 elif cr:nk|=1<<t
 return nb,nw,nk,1-sd
def sr(b,w,k,sd,qu,pl,dp,a,be,py):
 N[0]+=1
 if N[0]>=BUD:AB[0]=True;return 0
 if qu>=40:return 0
 ms=[];n=gen(b,w,k,sd,ms)
 if n==0:return -MATE+py
 if pl+py>=400:return 0
 if dp<=0 and not ms[0]>>10:return ev(b,w,k,sd)
 if dp<0:dp=0
 key=(b,w,k,sd,qu);e=TT.get(key);tm=-1
 if e and e[0]>=dp:
  s=e[2];s=s-py if s>MATE-128 else s+py if s<-MATE+128 else s
  if e[1]==1:return s
  if e[1]==2 and s>=be:return s
  if e[1]==3 and s<=a:return s
  tm=e[3]
 ms.sort(key=lambda v:-((6<<30)if v==tm else(5<<30)+(v>>10).bit_count()*8+(v>>42&1) if v>>10 else(4<<30)if v>>42 else(3<<30)+1 if v==KL[py*2] else(3<<30)if v==KL[py*2+1] else HI[sd*1024+(v&1023)]))
 a0=a;best=-MATE-1;bm=ms[0]
 for ix,mv in enumerate(ms):
  f=mv&31;t=mv>>5&31;c=mv>>10&0xFFFFFFFF;cr=mv>>42
  nb,nw,nk,ns=mk(b,w,k,sd,f,t,c,cr)
  q2=0 if c else qu+1
  if ix:
   s=-sr(nb,nw,nk,ns,q2,pl,dp-1,-a-1,-a,py+1)
   if AB[0]:return 0
   if a<s<be:s=-sr(nb,nw,nk,ns,q2,pl,dp-1,-be,-a,py+1)
  else:s=-sr(nb,nw,nk,ns,q2,pl,dp-1,-be,-a,py+1)
  if AB[0]:return 0
  if s>best:best=s;bm=mv
  if s>a:a=s
  if a>=be:
   if not c and not cr:
    if KL[py*2]!=mv:KL[py*2+1]=KL[py*2];KL[py*2]=mv
    HI[sd*1024+(mv&1023)]+=dp*dp+1
   break
 st=best+py if best>MATE-128 else best-py if best<-MATE+128 else best
 TT[key]=(dp,3 if best<=a0 else 2 if best>=be else 1,st,bm)
 return best
def root(b,w,k,sd,qu,pl):
 global KL,HI
 KL=[0]*256;HI=[0]*2048
 if len(TT)>200000:TT.clear()
 ms=[];n=gen(b,w,k,sd,ms)
 if n==1:return ms[0]
 order=ms[:];sc=[0]*n;best=ms[0]
 for d in range(1,65):
  N[0]=0;AB[0]=False;a=-MATE-1
  for i,mv in enumerate(order):
   f=mv&31;t=mv>>5&31;c=mv>>10&0xFFFFFFFF;cr=mv>>42
   nb,nw,nk,ns=mk(b,w,k,sd,f,t,c,cr)
   s=-sr(nb,nw,nk,ns,0 if c else qu+1,pl,d-1,-MATE-1,-a,1)
   if AB[0]:break
   sc[i]=s
   if s>a:a=s
  if AB[0]:break
  order=[o for _,o in sorted(zip(sc,order),key=lambda x:-x[0])]
  sc=sorted(sc,reverse=True);best=order[0]
  if sc[0]>=MATE-128:break
 return best
def fp(b,w,k,sd,f,t,c):
 if not c:return[f,t]
 th=w if sd==0 else b;oc=(b|w)^(1<<f);kg=k>>f&1;cr=CR[sd];mf=0 if sd==0 else 2
 def r(q,oc,th,tk,p):
  if q==t and tk==c:return p
  for d in range(0 if kg else mf,4 if kg else mf+2):
   l=J[q*4+d]
   if l<0 or oc>>l&1:continue
   m=S[q*4+d]
   if not th>>m&1:continue
   if not kg and cr>>l&1:
    if l==t and tk|(1<<m)==c:return p+[l]
   else:
    x=r(l,oc^(1<<m),th^(1<<m),tk|(1<<m),p+[l])
    if x:return x
 return r(f,oc,th,0,[f]) or[f,t]
def post(p,body):
 r=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r) as x:return json.load(x)
 except urllib.error.HTTPError as e:sys.exit(p+": HTTP "+str(e.code))
def choose(g):
 s=g["position"].split();b=w=k=0
 for i,ch in enumerate(s[0]):
  if ch=="b":b|=1<<i
  elif ch=="B":b|=1<<i;k|=1<<i
  elif ch=="w":w|=1<<i
  elif ch=="W":w|=1<<i;k|=1<<i
 sd=int(s[1]=="w");qu=int(s[2])
 mv=root(b,w,k,sd,qu,g.get("plies",0))
 pth=fp(b,w,k,sd,mv&31,mv>>5&31,mv>>10&0xFFFFFFFF)
 mv_s="".join(F[(q&3)*2+((q>>2)&1)]+str((q>>2)+1) for q in pth)
 if mv_s not in g["legal_moves"]:
  print("WARN move not legal:",mv_s,file=sys.stderr);mv_s=g["legal_moves"][0]
 return mv_s
def main():
 while True:
  g=post("/game",{})
  if g["status"]=="done":break
  while g["status"]=="your_move":
   g=post("/move",{"game":g["game"],"move":choose(g)})
  print("game",g["game"],g.get("outcome"),g.get("reason"),file=sys.stderr)
 print("done:",g.get("wins"),"won,",g.get("draws"),"drawn,",g.get("losses"),"lost",file=sys.stderr)
main()
