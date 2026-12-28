"""Audit archived one-check, one-error results using concrete BFS reference.
Run alongside run_pilot.py and budgetpilot_noattest.csv from the archive.
"""
import math
from collections import Counter
from functools import lru_cache
import pandas as pd
from run_pilot import topology, oracle
p=pd.read_csv('budgetpilot_noattest.csv')
assert not p.duplicated(['case','flip','budget']).any()
assert len(p)==9216 and p.case.nunique()==256 and p.topology.nunique()==16
assert (p.groupby('topology').case.nunique()==16).all()
assert (p.groupby('case').size()==36).all()
q=p.query('flip>=0 and budget==1')
zero=p.query('flip>=0 and budget==0').set_index(['case','flip'])
assert len(q)==2048 and q.truth.value_counts().to_dict()=={0:1024,1:1024}
tops={i:topology(7782100+i,'primary' if i<8 else 'redundancy',1+i%2,1+(i//2)%2,False) for i in range(16)}
@lru_cache(None)
def outcomes(ti,src,iso,w):
    return tuple(map(bool,oracle(tops[ti],[(w>>j)&1 for j in range(12)],src,iso)))
def verdict(xs):
    vals=set(xs)
    assert vals
    return int(next(iter(vals))) if len(vals)==1 else -1
def entropy(xs):
    a=sum(xs)/len(xs)
    return -a*math.log2(a)-(1-a)*math.log2(1-a) if 0<a<1 else 0.
counts=Counter(); errors=Counter(); checked=0
for r in q.itertuples():
    ti,src,iso,w=map(int,r.case.split('-'))
    assert ti==r.topology
    assert len(tops[ti]['options'])==12
    assert outcomes(ti,src,-1,w)==(False,True)
    truth=int(all(outcomes(ti,src,iso,w)))
    assert truth==r.truth
    local=w&15; remote=w>>4; report=remote^(1<<r.flip)
    cand=[report]+[report^(1<<j) for j in range(8)]
    assert len(set(cand))==9 and remote in cand
    labels={b:int(all(outcomes(ti,src,iso,(b<<4)|local))) for b in cand}
    before=verdict(labels.values())
    assert int(before!=-1)==zero.loc[(r.case,r.flip),'greedy']
    counts['zero']+=before!=-1
    errors['zero']+=before!=-1 and before!=truth
    expected=[]; gains=[]; definite_probability=[]
    for j in range(8):
        subset={v:[labels[b] for b in cand if (b>>j)&1==v] for v in [0,1]}
        assert all(subset.values()) # all 8 facts initially uncertain
        actual=verdict(subset[(remote>>j)&1])
        expected.append(actual)
        errors['random_possible']+=actual!=-1 and actual!=truth
        gains.append(round(entropy(list(labels.values()))-sum(len(vals)*entropy(vals) for vals in subset.values())/9,12))
        definite_probability.append(sum(len(vals) for vals in subset.values() if verdict(vals)!=-1)/9)
    checked+=8
    random=sum(x!=-1 for x in expected)/8
    assert abs(random-r.random)<1e-12
    counts['random_resolving_choices']+=sum(x!=-1 for x in expected)
    dep=min(range(8),key=lambda j:(tops[ti]['options'][4+j][1]!='dep',j))
    greedy=max(range(8),key=lambda j:(gains[j],-j))
    optimal=max(range(8),key=lambda j:(definite_probability[j],-j))
    for name,j in [('dependency_first',dep),('greedy',greedy),('optimal',optimal)]:
        v=expected[j]; assert int(v!=-1)==getattr(r,name)
        counts[name]+=v!=-1
        errors[name]+=v!=-1 and v!=truth
assert not any(errors.values())
print('Independent concrete reference audit of archived one-error trials, zero and one check')
print(f'Cases: {p.case.nunique()}; topologies: {p.topology.nunique()}; one-error trials: {len(q)}; all eight first checks informative in every trial.')
print(f'Concrete reference evaluations (including pre-action): {outcomes.cache_info().misses}')
for name in ['zero','dependency_first','greedy','optimal']:
    print(f'{name}: {counts[name]}/{len(q)} = {100*counts[name]/len(q):.4f}%')
print(f'Random: {counts["random_resolving_choices"]}/{checked} equally likely first-check choices = {100*counts["random_resolving_choices"]/checked:.4f}%')
print('Wrong definite decisions:',dict(errors))
print('PASS: all archived one-check coverage indicators and zero-check coverage reproduced using the concrete reference evaluator.')
