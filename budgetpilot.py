import sys,itertools,math,functools
import numpy as np,pandas as pd
from pathlib import Path
attested = '--attested' in sys.argv
output = Path(__file__).resolve().parent / ('budgetpilot_attested.csv' if attested else 'budgetpilot_noattest.csv')
from run_pilot import topology,worlds,reaches,reach,availability,oracle,host
rows=[]; W=worlds(12); aidx=np.arange(4096)&15;bidx=np.arange(4096)>>4; BV=worlds(8); near=(BV[:,None,:]!=BV[None,:,:]).sum(2)<=1
for ti in range(16):
 seed=7782100+ti; fam='primary' if ti<8 else 'redundancy';t=topology(seed,fam,1+ti%2,1+(ti//2)%2,False);rng=np.random.default_rng(seed);pre=reaches(t,W); pv=availability(t,W,pre)
 # Candidate contexts exhaustively crossed; sample outcomes at topology level.
 pools={False:[],True:[]}; contexts={}
 for iso in range(4):
  R=reaches(t,W,iso); V=availability(t,W,R)
  for z in range(4):
   src=host(0,z); J=(~reach(R,src,t['target']))&V; E=pv&reach(pre,src,t['target']); contexts[(src,iso)]=(J,E)
   for truth in (False,True):pools[truth].extend((src,iso,int(w)) for w in np.flatnonzero(E&(J==truth)))
 for truth,pool in pools.items():
  for k in rng.choice(len(pool),min(8,len(pool)),replace=False):
   src,iso,w=pool[k];ctx=f'{src}-{iso}';J,E=contexts[(src,iso)]
   if True:
    w=int(w); assert all(oracle(t,W[w],src,iso))==truth; actual=int(bidx[w]);base=(aidx==aidx[w]) & (E if attested else True);
    for flip in [-1]+list(range(8)):
     report=actual if flip<0 else actual^(1<<flip); ids=tuple(map(int,np.flatnonzero(base&near[report,bidx]))); assert w in ids
     def definite(ids):return all(J[i]==J[ids[0]] for i in ids)
     def parts(ids,j):return tuple(tuple(i for i in ids if bool(W[i,4+j])==v) for v in (False,True))
     def ent(ids):
      if not ids:return 0.
      q=sum(int(J[i]) for i in ids)/len(ids);return -q*math.log2(q)-(1-q)*math.log2(1-q) if 0<q<1 else 0.
     @functools.lru_cache(None)
     def opt(ids,b):
      if definite(ids):return 1.,-1
      if b==0:return 0.,-1
      vals=[]
      for j in range(8):
       ps=parts(ids,j)
       if all(ps):vals.append((sum(len(s)*opt(s,b-1)[0] for s in ps)/len(ids),-j))
      if not vals:return 0.,-1
      v,j=max(vals);return v,-j
     def greedy(ids):
      vals=[]
      for j in range(8):
       ps=parts(ids,j)
       if all(ps):vals.append((round(ent(ids)-sum(len(s)*ent(s) for s in ps)/len(ids),12),-j))
      return -max(vals)[1] if vals else -1
     for b in (0,1,2,3):
      rec={'topology':ti,'case':f'{ti}-{ctx}-{w}','family':fam,'flip':flip,'truth':int(truth),'budget':b}
      for pol in ['greedy','optimal','dependency_first']:
       state=ids
       for left in range(b,0,-1):
        if definite(state):break
        if pol=='greedy':j=greedy(state)
        elif pol=='optimal':j=opt(state,left)[1]
        else:j=next((j for j in sorted(range(8),key=lambda j:(t['options'][4+j][1]!='dep',j)) if all(parts(state,j))),-1)
        if j<0:break
        state=parts(state,j)[int(W[w,4+j])];assert w in state
       rec[pol]=int(definite(state));assert not rec[pol] or int(J[state[0]])==truth
      rec['random']=sum(definite(tuple(i for i in ids if all(W[i,4+j]==W[w,4+j] for j in js))) for js in itertools.combinations(range(8),b))/math.comb(8,b)
      rows.append(rec)
print('new topology diagnostic')
out=pd.DataFrame(rows);out.to_csv(output,index=False);print('cases',out.case.nunique(),'topologies',out.topology.nunique(),'rows',len(out));print(out.assign(errors=(out.flip>=0).astype(int)).groupby(['errors','budget'])[['random','dependency_first','greedy','optimal']].mean().round(4).to_string());print(out.query('flip>=0').groupby(['truth','budget'])[['random','dependency_first','greedy','optimal']].mean().round(4).to_string())
