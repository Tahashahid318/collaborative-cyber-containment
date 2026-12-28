import math,time,platform,itertools,sys,json
from pathlib import Path
from collections import defaultdict,deque
import numpy as np,pandas as pd
OUT=Path(__file__).resolve().parent; SEED=20261202; N=18
zone=np.array([-1,0,1,2,3,0,1,2,3,-1,4,5,6,7,4,5,6,7])
def host(d,z):return d*9+5+z
def router(d,z):return d*9+1+z
def pair(a,b):return tuple(sorted((int(a),int(b))))
def own(n):return n//9

def topology(seed,family,links,dep_exp,sym):
 r=np.random.default_rng(seed);base=set();opts=[];deps=[]
 roots=[host(d,int(r.integers(4))) for d in (0,1)];target=host(1,int(r.integers(4)))
 for d in (0,1):
  for z in range(4):base.add(pair(router(d,z),host(d,z)))
  order=list(map(int,r.permutation(4)))
  for z in order[:2]:base.add(pair(d*9,router(d,z)))
  cand=[pair(d*9,router(d,z)) for z in order[2:]];alt=[pair(router(d,i),router(d,j)) for i,j in itertools.combinations(range(4),2)];r.shuffle(alt)
  if family=='redundancy':base.add(alt.pop());base.add(alt.pop())
  for e in (cand+alt)[:(4 if sym else (2 if d==0 else 5))]:opts.append((d,'link',e))
 a=list(map(int,r.permutation(4)));b=list(map(int,r.permutation(4)));cross=[pair(router(0,a[i]),router(1,b[i])) for i in range(links)];base.update(cross)
 for d in ([int(r.integers(2))] if dep_exp==1 else [0,1]):
  p=int(r.choice([host(1-d,z) for z in range(4) if host(1-d,z)!=roots[1-d]]));deps.append((roots[d],p))
 for d in (0,1):
  pool=[(roots[d],host(k,z)) for k in (0,1) for z in range(4) if host(k,z) not in roots and (roots[d],host(k,z)) not in deps]
  remote=[p for p in pool if own(p[1])!=d];r.shuffle(remote);chosen=[remote[0]];rest=[p for p in pool if p not in chosen];r.shuffle(rest);chosen+=rest[:(1 if sym or d==0 else 2)]
  for p in chosen:opts.append((d,'dep',p))
 opts.sort(key=lambda v:(v[0],v[1],v[2]))
 return dict(seed=int(seed),family=family,links=links,dep_exp=dep_exp,base=sorted(base),cross=cross,options=opts,deps=deps,roots=roots,target=target)

def worlds(k):return ((np.arange(1<<k,dtype=np.uint32)[:,None]>>np.arange(k,dtype=np.uint32))&1).astype(bool)
def reaches(t,W,iso=-1,local=None):
 R=np.broadcast_to(np.left_shift(np.uint32(1),np.arange(N,dtype=np.uint32)),(len(W),N)).copy()
 def add(e,on):
  a,b=e
  if local is not None and not own(a)==own(b)==local:return
  if iso!=-1 and ((zone[a]==iso)!=(zone[b]==iso)):return
  R[:,a]|=np.where(on,np.uint32(1<<b),np.uint32(0));R[:,b]|=np.where(on,np.uint32(1<<a),np.uint32(0))
 for e in t['base']:add(e,True)
 for j,(_,k,e) in enumerate(t['options']):
  if k=='link':add(e,W[:,j])
 for k in range(N):R|=np.where((R & np.uint32(1<<k))!=0,R[:,k,None],np.uint32(0))
 return R
def reach(R,a,b):return (R[:,a]&np.uint32(1<<b))!=0
def availability(t,W,R):
 a=np.ones(len(W),bool)
 for d,s in enumerate(t['roots']):a &= reach(R,d*9,s)
 for s,p in t['deps']:a &= reach(R,s,p)
 for j,(_,k,(s,p)) in enumerate(t['options']):
  if k=='dep':a &= ~W[:,j] | reach(R,s,p)
 return a

def oracle(t,actual,source,iso):
 # Separate concrete implementation: adjacency BFS and recursive mandatory dependency evaluation.
 adj=[[] for _ in range(N)];req=defaultdict(list);edges=list(t['base'])
 for s,p in t['deps']:req[s].append(p)
 for on,(_,k,(u,v)) in zip(actual,t['options']):
  if on:
   if k=='link':edges.append((u,v))
   else:req[u].append(v)
 for u,v in edges:
  if iso!=-1 and ((zone[u]==iso)!=(zone[v]==iso)):continue
  adj[u].append(v);adj[v].append(u)
 def can(u,v):
  q=deque([u]);seen={u}
  while q:
   x=q.popleft()
   if x==v:return True
   for y in adj[x]:
    if y not in seen:seen.add(y);q.append(y)
  return False
 def operational(s):return all(can(s,p) and operational(p) for p in req[s])
 return not can(source,t['target']),all(can(d*9,s) and operational(s) for d,s in enumerate(t['roots']))

def summary_catalogue(t,W,d):
 loc=reaches(t,W,local=d);term={d*9,t['roots'][d]};term.update(v for e in t['cross'] for v in e if own(v)==d)
 if own(t['target'])==d:term.add(t['target'])
 for s,p in t['deps']+[e for _,k,e in t['options'] if k=='dep']:
  if own(p)==d:term.add(p)
 names=[];cols=[]
 for a,b in itertools.combinations(sorted(term),2):names.append(f'local_path_{a}_{b}');cols.append(reach(loc,a,b))
 for z in range(4):
  idx=[j for j,(o,k,(s,p)) in enumerate(t['options']) if o==d and k=='dep' and own(p)!=d and zone[p]%4==z]
  if idx:names.append(f'optional_remote_requirement_zone_{z}');cols.append(W[:,idx].any(1))
 val=reach(loc,d*9,t['roots'][d]).copy()
 for s,p in t['deps']:
  if own(s)==own(p)==d:val &= reach(loc,s,p)
 for j,(o,k,(s,p)) in enumerate(t['options']):
  if o==d and k=='dep' and own(p)==d:val &= ~W[:,j] | reach(loc,s,p)
 names.append('local_essential_obligations_satisfied');cols.append(val)
 return names,np.stack(cols,axis=1)

def verdict(v):
 if len(v)==0:return -2
 if v.all():return 1
 if not v.any():return 0
 return -1
def ent(p):
 p=np.clip(np.asarray(p,dtype=float),1e-15,1-1e-15);return -(p*np.log2(p)+(1-p)*np.log2(1-p))
def select(ids,rem,F,J,cost):
 # No actual world index or actual label supplied to policy.
 if not rem:return None
 x=F[np.ix_(ids,rem)];y=J[ids].astype(int);n=len(ids);ones=x.sum(0);pos=(x*y[:,None]).sum(0);tot=y.sum()
 gain=ent(tot/n)-(ones/n)*ent(np.divide(pos,ones,out=np.zeros(len(ones)),where=ones!=0))-((n-ones)/n)*ent(np.divide(tot-pos,n-ones,out=np.zeros(len(ones)),where=ones!=n))
 split=ent(ones/n);j=max(range(len(rem)),key=lambda k:(round(float(gain[k]/cost),12),round(float(split[k]),12),-rem[k]))
 return None if split[j]<1e-10 else rem[j]
def statuses(ids,J,S,V):return verdict(J[ids]),verdict(S[ids]),verdict(V[ids]),len(ids)
def adaptive(init,menu,F,J,S,V,reply,cost):
 ids=init.copy();rem=list(menu);steps=[(0,*statuses(ids,J,S,V),0,-1,-1)];b=0;r=0
 while steps[-1][1]==-1:
  j=select(ids,rem,F,J,cost)
  if j is None:break
  ans=bool(reply(j));ids=ids[F[ids,j]==ans];rem.remove(j);b+=cost;r+=1;steps.append((b,*statuses(ids,J,S,V),r,j,int(ans)))
 return steps
def bulk(init,F,J,S,V,answer,indices,cost,mode):
 pre=(0,*statuses(init,J,S,V),0,-1,-1)
 if pre[1]!=-1:return [pre]
 ids=init.copy()
 if mode=='context':ids=ids[(S[ids]==answer[0])&(V[ids]==answer[1])]
 else:
  for j,a in zip(indices,answer):ids=ids[F[ids,j]==a]
 return [pre,(cost,*statuses(ids,J,S,V),1,-2,-1)]

def case_run(tid,phase,t,w,context,W,F,S,V,elig,na,nb,idbits,ns,weight,cat,checks):
 source,iso=context;J=S&V;actual=W[w].copy();a=actual[:na];b=actual[na:];init=np.flatnonzero(elig&(W[:,:na]==a).all(1));bview=np.flatnonzero(elig&(W[:,na:]==b).all(1));assert w in init and w in bview
 truth=oracle(t,actual,source,iso);assert truth==(bool(S[w]),bool(V[w]));assert oracle(t,actual,source,-1)==(False,True);checks['actual_oracle']+=1;checks['pre_oracle']+=1
 # Local replies indexed only by B values, using zero as placeholder for all A values.
 local_row=sum(int(x)<<(na+j) for j,x in enumerate(b));reply=lambda j:F[local_row,j]
 direct=oracle(t,np.concatenate([a,b]),source,iso) # B gets all A values in charged request.
 cost=2+idbits+1;menus={'facts':range(nb),'summaries':range(nb,nb+ns),'hybrid':range(nb+ns)};paths={};timings={}
 for p,m in menus.items():
  st=time.perf_counter();paths[p]=adaptive(init,m,F,J,S,V,reply,cost);timings[p]=time.perf_counter()-st
 for p,idx,ans,c,mode in [('bulk_facts',range(nb),[reply(j) for j in range(nb)],2+nb,'bulk'),('boundary_batch',range(nb,nb+ns),[reply(j) for j in range(nb,nb+ns)],2+ns,'bulk'),('context_verdict',[],direct,2+na+2,'context')]:
  st=time.perf_counter();paths[p]=bulk(init,F,J,S,V,ans,idx,c,mode);timings[p]=time.perf_counter()-st
 paths['zero']=[(0,*statuses(init,J,S,V),0,-1,-1)];timings['zero']=0
 rows=[];traces=[];initial=paths['zero'][0][1];cid=f'{tid}:{source}:{iso}:{w}'
 for p,steps in paths.items():
  prev=(-1,-1,-1);lastn=len(init);first=firstbyte=None
  for bits,j,s,v,n,r,q,ans in steps:
   assert 0<n<=lastn;lastn=n
   for old,new,true in zip(prev,(j,s,v),(all(truth),*truth)):
    assert old==-1 or old==new;assert new==-1 or new==int(true);checks['verdict_checks']+=1
   prev=(j,s,v)
   if p in menus:byte=r*(8*math.ceil((2+idbits)/8)+8)
   elif p=='bulk_facts':byte=0 if bits==0 else 8+8*math.ceil(nb/8)
   elif p=='boundary_batch':byte=0 if bits==0 else 8+8*math.ceil(ns/8)
   elif p=='context_verdict':byte=0 if bits==0 else 8*math.ceil((2+na)/8)+8
   else:byte=0
   if j>=0 and first is None:first=bits;firstbyte=byte
   traces.append(dict(topology=tid,phase=phase,family=t['family'],case=cid,policy=p,bits=bits,byte_bits=byte,verdict=j,security_verdict=s,availability_verdict=v,worlds=n,rounds=r,query=q,answer=ans))
  last=steps[-1];rows.append(dict(topology=tid,phase=phase,family=t['family'],links=t['links'],dep_exp=t['dep_exp'],case=cid,world_id=w,source=source,isolation=iso,category=cat,weight=weight,security=int(truth[0]),availability=int(truth[1]),joint=int(all(truth)),initial=initial,b_locally_decidable=int(verdict(J[bview])>=0),initial_worlds=len(init),policy=p,first_bits=first,first_byte_bits=firstbyte,final_verdict=last[1],final_worlds=last[4],final_bits=last[0],rounds=last[5],disclosure_bits=math.log2(len(init)/last[4]),a_disclosed_facts=na if p=='context_verdict' and initial==-1 else 0,query_cost=cost,summary_count=ns,local_facts=na,remote_facts=nb,inference_seconds=timings[p]))
 return rows,traces

def run_topology(seed,phase,family,l,d,i,sym):
 st=time.perf_counter();t=topology(seed,family,l,d,sym);na=sum(o==0 for o,_,_ in t['options']);nb=len(t['options'])-na;W=worlds(na+nb)
 ss=time.perf_counter();names,Bsum=summary_catalogue(t,W,1);summary_seconds=time.perf_counter()-ss;F=np.column_stack((W[:,na:],Bsum));idbits=max(1,math.ceil(math.log2(F.shape[1])))
 ids=np.arange(len(W)) & ~((1<<na)-1);assert np.array_equal(F,F[ids]);checks=defaultdict(int);checks['locality_rows']+=len(W)
 pre=reaches(t,W);preV=availability(t,W,pre);contexts={};pool=defaultdict(list);r=np.random.default_rng(np.random.SeedSequence([seed,892]));excluded=defaultdict(int)
 for iso in range(4):
  R=reaches(t,W,iso);V=availability(t,W,R)
  for z in range(4):
   source=host(0,z);S=~reach(R,source,t['target']);threat=reach(pre,source,t['target']);elig=preV&threat;context=(source,iso);contexts[context]=(S,V,elig)
   for w in r.choice(len(W),size=12,replace=False):
    w=int(w)
    if not elig[w]:excluded['not_operational']+=int(not preV[w]);excluded['no_threat']+=int(not threat[w]);excluded['union']+=1;continue
    sec,av=oracle(t,W[w],source,iso);assert (sec,av)==(bool(S[w]),bool(V[w]));checks['pool_oracle']+=1
    cat='A' if sec and av else 'B' if av else 'C' if sec else 'D';pool[cat].append((context,w))
 total=sum(map(len,pool.values()));tid=f'{phase}-{family}-{l}{d}-{i:02d}';rows=[];traces=[];sc={}
 for cat,cands in sorted(pool.items()):
  k=min(8,len(cands));sc[cat]=k
  for ix in r.choice(len(cands),size=k,replace=False):
   ctx,w=cands[int(ix)];S,V,elig=contexts[ctx];a,b=case_run(tid,phase,t,w,ctx,W,F,S,V,elig,na,nb,idbits,len(names),len(cands)/k/total,cat,checks);rows+=a;traces+=b
 if i==0:
  src,iso=host(0,0),1;S,V,elig=contexts[(src,iso)]
  for j,w in enumerate(W):assert oracle(t,w,src,iso)==(bool(S[j]),bool(V[j]));checks['exhaustive_world_checks']+=1
  for _ in range(12):
   w=int(r.integers(len(W)));known=r.choice(len(t['options']),size=int(r.integers(3,len(t['options'])+1)),replace=False);ids=np.flatnonzero((W[:,known]==W[w,known]).all(1));concrete=[all(oracle(t,W[x],src,iso)) for x in ids];assert verdict(np.array(concrete))==verdict((S&V)[ids]);checks['partial_reference_checks']+=1
 manifest=dict(topology=tid,phase=phase,family=family,links=l,dep_exp=d,seed=seed,symmetric=sym,local_facts=na,remote_facts=nb,query_id_bits=idbits,summary_count=len(names),candidate_count=192,eligible=total,excluded=dict(excluded),pool_counts={c:len(pool[c]) for c in 'ABCD'},sample_counts=sc,elapsed_s=time.perf_counter()-st,summary_table_seconds=summary_seconds,public_model=t,summary_catalogue=names,verification=dict(checks))
 return rows,traces,manifest

def fixtures():
 assert verdict(np.array([],bool))==-2;assert verdict(np.array([True,True]))==1;assert verdict(np.array([False,False]))==0;assert verdict(np.array([False,True]))==-1
 S=np.array([True,False]);V=np.array([False,True]);assert verdict(S)==verdict(V)==-1 and verdict(S&V)==0
 t=dict(base=[(0,1),(1,5),(0,2),(2,6),(2,11),(9,11),(11,15),(9,12),(12,16)],cross=[(2,11)],options=[],deps=[(6,16)],roots=[6,16],target=15)
 for iso,y in [(-1,(False,True)),(0,(True,True)),(1,(True,False)),(2,(False,True))]:
  assert oracle(t,[],5,iso)==y;W=worlds(0);R=reaches(t,W,iso);assert (bool(~reach(R,5,15)[0]),bool(availability(t,W,R)[0]))==y
 return 9

def main():
 fix=fixtures();rows=[];traces=[];man=[];start=time.perf_counter()
 for phase,families,count,sym in [('development',['primary','redundancy'],6,False),('replication',['primary','redundancy'],8,False),('symmetric',['primary'],4,True)]:
  for f in families:
   for l,d in itertools.product((1,2),repeat=2):
    for i in range(count):
     seed=int(np.random.SeedSequence([SEED,{'development':1,'replication':2,'symmetric':3}[phase],1 if f=='primary' else 2,l,d,i]).generate_state(1)[0]);a,b,m=run_topology(seed,phase,f,l,d,i,sym);rows+=a;traces+=b;man.append(m);print(phase,f,l,d,len(man),len(rows)//7,round(time.perf_counter()-start,1),flush=True)
 pd.DataFrame(rows).to_csv(OUT/'cases.csv.gz',index=False,compression={'method':'gzip','mtime':0});pd.DataFrame(traces).to_csv(OUT/'traces.csv.gz',index=False,compression={'method':'gzip','mtime':0});(OUT/'topologies.json').write_text(json.dumps(man,indent=2))
 sums=defaultdict(int)
 for m in man:
  for k,v in m['verification'].items():sums[k]+=v
 summary=dict(seed=SEED,topologies=len(man),cases=len(rows)//7,trace_rows=len(traces),fixture_checks=fix,verification=dict(sums),seconds=time.perf_counter()-start,python=sys.version,numpy=np.__version__,pandas=pd.__version__,platform=platform.platform());(OUT/'run_summary.json').write_text(json.dumps(summary,indent=2));print(summary,flush=True)
if __name__=='__main__':main()
