from pathlib import Path
from itertools import product,permutations,combinations,accumulate
from collections import deque
from fractions import Fraction as F
import json,math
run=Path('/home/matteo/Documents/obsidian/outputs/aapp-transcript-update-2026-11-27')
checks=[]
def check(name,actual,expected):
    assert actual==expected,(name,actual,expected)
    checks.append({'name':name,'passed':True,'actual':actual,'expected':expected})
def exscan(a):return [0]+list(accumulate(a))[:-1] if a else []
letters=list('ABCDEFGH')
check('Gather letters',[letters[i] for i in [1,5,0,2,2,4]],list('BFACCE'))
source=[3,7,0,1,4,0,0,4,5,3,1,0]
check('Gather numeric quiz',[source[i] for i in [1,9,6,9,3]],[7,3,0,3,1])
idx=[2,4,1,5,5,0,4,2,1,2,1,4]
out=[None]*6
for value,destination in zip(source,idx):out[destination]=value
check('Ordered scatter numeric quiz',out,[0,1,3,None,0,4])
out=[None]*6
for value,destination in zip(list('ABCDEF'),[1,5,0,2,3,4]):out[destination]=value
check('Permutation scatter',out,list('CADEFB'))
out=[0]*6
for value,destination in zip([2,3,1,1,5,6],[1,5,0,2,2,4]):out[destination]+=value
check('Merge scatter',out,[1,2,6,0,6,3])
check('Zip example',[v for pair in zip([1,2,3],[10,20,30]) for v in pair],[1,10,2,20,3,30])
edges=[(0,2),(1,2),(2,0),(2,3),(3,0),(3,1)]
counts=[sum(v==i for u,v in edges) for i in range(4)]
ptr=exscan(counts)+[len(edges)]
cursor=ptr[:-1].copy();nbr=[None]*len(edges)
for u,v in edges:nbr[cursor[v]]=u;cursor[v]+=1
check('PageRank indegrees and row pointers',[counts,ptr],[[2,1,2,1],[0,2,3,5,6]])
check('PageRank incoming source storage',nbr,[2,3,3,0,1,2])
old=[F(1,4)]*4;d=F(85,100);base=(1-d)/4
push=[base]*4;degree=[sum(u==i for u,v in edges) for i in range(4)]
for u,v in edges:push[v]+=d*old[u]/degree[u]
pull=[base+d*sum((old[u]/degree[u] for u in nbr[ptr[v]:ptr[v+1]]),F(0)) for v in range(4)]
check('PageRank push and pull exact equality',push,pull)
check('PageRank first iteration',[str(x) for x in pull],['1/4','23/160','37/80','23/160'])
check('PageRank mass conservation',str(sum(pull)),'1')
check('Amortization strict first win',next(k for k in range(1,20) if 12<2*k),7)
check('Amortization practice strict first win',next(k for k in range(1,20) if 20<3*k),7)
mask=[0,1,1,0,0,1,1,1];p=exscan(mask)
packed=[letters[i] for i in range(8) if mask[i]]
check('Pack prefix and values',[p,packed],[[0,0,1,2,2,2,3,4],list('BCFGH')])
check('Unpack example',[packed[p[i]] if mask[i] else '_' for i in range(8)],['_','B','C','_','_','F','G','H'])
mask=[1,0,0,1,1,0,0,0];q=exscan([1-b for b in mask]);Z=sum(1-b for b in mask)
dest=[Z+i-q[i] if b else q[i] for i,b in enumerate(mask)];out=[None]*8
for i,j in enumerate(dest):out[j]=letters[i]
check('Split prefix, destinations and values',[q,dest,out],[[0,0,1,2,2,2,3,4],[5,0,1,6,7,2,3,4],list('BCFGHADE')])
cases=0
for n in range(9):
 for mask in product([0,1],repeat=n):
    q=exscan([1-b for b in mask]);Z=sum(1-b for b in mask)
    dest=[Z+i-q[i] if b else q[i] for i,b in enumerate(mask)]
    assert sorted(dest)==list(range(n))
    output=[None]*n
    for i,j in enumerate(dest):output[j]=i
    assert output==[i for i,b in enumerate(mask) if not b]+[i for i,b in enumerate(mask) if b]
    assert [output[dest[i]] for i in range(n)]==list(range(n))
    if n:assert q[-1]+(1-mask[-1])==Z
    cases+=1
check('Split uniqueness, stability, inverse, and totals through eight items',cases,511)
mask=[0,1,0,1];q=exscan([1-b for b in mask])
check('Last-one split counterexample',[q[-1]+1,q[-1]+1-mask[-1]],[3,2])
keys=[2,0,1,3,3,1,1,2];sizes=[keys.count(k) for k in range(4)];offset=exscan(sizes)
dest=[offset[k]+keys[:i].count(k) for i,k in enumerate(keys)];out=[None]*8
for i,j in enumerate(dest):out[j]=letters[i]
check('Stable binning',[sizes,offset,dest,out],[[1,3,2,2],[0,1,4,6],[4,0,1,6,7,2,3,5],list('BCFGAHDE')])
check('Slide crossover annotation inequality',29.404160<29.629440,True)
check('Neighboring sort-win row',43.844608<43.859966,True)
c=[2,0,0,1,0,3,2,0,1]
check('Expand offsets and length',[exscan(c),sum(c)],[[0,2,2,2,3,3,6,8,8],9])
check('Expand practice',[exscan([0,3,1,0,2]),sum([0,3,1,0,2])],[[0,0,3,4,4],6])
check('Illustrative layout bytes',[1024*12,1024*16,16*3*4,16*4],[12288,16384,192,64])

parents={0:[],1:[0],2:[0],3:[0],4:[1],5:[2,3],6:[4,5],7:[5],8:[6,7]}
depth={}
for node,deps in parents.items():depth[node]=1+max([depth[x] for x in deps],default=0)
check('Unit DAG work and span',[len(parents),max(depth.values())],[9,5])
def best_unit_time(p):
    all_done=(1<<len(parents))-1;seen={0};queue=deque([(0,0)])
    while queue:
        done,time=queue.popleft()
        if done==all_done:return time
        ready=[v for v,deps in parents.items() if not done>>v&1 and all(done>>x&1 for x in deps)]
        for chosen in combinations(ready,min(p,len(ready))):
            after=done|sum(1<<x for x in chosen)
            if after not in seen:seen.add(after);queue.append((after,time+1))
check('Unit DAG minimum ideal times on two and three workers',[best_unit_time(2),best_unit_time(3)],[6,5])
check('Work span practice',[2+3+5+1,2+max(3,5)+1],[11,8])
def static(n,p,c):
    result=[[] for _ in range(p)]
    for k,start in enumerate(range(0,n,c)):result[k%p].extend(range(start,min(start+c,n)))
    return result
check('Static scheduling example',static(10,4,4),[[0,1,2,3],[4,5,6,7],[8,9],[]])
check('Static scheduling practice',static(11,3,2),[[0,1,6,7],[2,3,8,9],[4,5,10]])
first_states=set()
for order in permutations([2,3,4,5]):
 if order.index(3)>order.index(4):continue
 a,b,c=7,5,3
 for task in order:
    if task==2:c=a+5
    elif task==3:a+=2
    elif task==4:a+=4
    elif task==5:b+=3;c+=3
 first_states.add((a,b,c))
check('Pthreads atomic-action first-phase tuples',sorted(first_states),[(13,8,c) for c in [12,14,15,17,18,21]])
last_states=set()
for a,b,c in first_states:
 for order in [(6,7),(7,6)]:
    aa,bb=a,b
    for task in order:
        if task==6:bb+=7;aa=5
        else:temp=aa;bb+=temp;aa+=2
    last_states.add((aa,bb,c))
check('Pthreads atomic-action final tuple count',len(last_states),12)
check('Pthreads final D1,D2 pairs',sorted({(a,b) for a,b,c in last_states}),[(5,28),(7,20)])
outcomes=set()
for order in permutations('wX rY wY rX'.split()):
 if order.index('wX')>order.index('rY') or order.index('wY')>order.index('rX'):continue
 x=y=calls=0
 for op in order:
    if op=='wX':x=1
    elif op=='wY':y=1
    elif op=='rY':calls+=y==0
    elif op=='rX':calls+=x==0
 outcomes.add(calls)
check('Ideal sequential-consistency two-flag call counts',sorted(outcomes),[0,1])
check('Two-rectangle midpoint integral',str(F(1,2)*(F(64,17)+F(64,25))),'1344/425')
def weighted(weights,parents):
    finish={}
    pending=set(weights)
    while pending:
        ready=[v for v in pending if all(u in finish for u in parents[v])]
        assert ready
        for v in ready:finish[v]=weights[v]+max([finish[u] for u in parents[v]],default=0);pending.remove(v)
    return sum(weights.values()),max(finish.values()),finish
w={1:100,2:90,3:50,4:250,5:70,6:300};pa={1:[],2:[1],3:[1],4:[1],5:[2,3],6:[4,5]}
W,S,finish=weighted(w,pa)
check('Weighted DAG one work, span and completion times',[W,S,finish],[860,650,{1:100,2:190,3:150,4:350,5:260,6:650}])
check('Weighted DAG one coarsening preserves ideal span',100+max(90+50+70,250)+300,650)
w={1:50,2:50,3:50,4:75,5:75,6:100,7:100,8:200};pa={1:[],2:[],3:[1,2],4:[],5:[3],6:[3],7:[3,5,6],8:[4,7]}
W,S,finish=weighted(w,pa)
check('Weighted DAG two work, span and completion times',[W,S,finish],[700,500,{1:50,2:50,3:100,4:75,5:175,6:200,7:300,8:500}])
check('SIMD chunk adjustment',math.ceil(5/4)*4,8)
initial=list(range(57));seq=initial.copy()
for i in range(40):seq[i]=seq[i+17]
def chunked(starts):
    a=initial.copy()
    for start in starts:
        writes=[(i,a[i+17]) for i in range(start,min(start+16,40))]
        for i,v in writes:a[i]=v
    return a
check('Ascending 16-lane distance-17 read-before-write chunks',chunked(range(0,40,16)),seq)
check('Reversing distant chunks can change that in-place loop',chunked(reversed(list(range(0,40,16))))!=seq,True)
check('Nested-team count',3*2,6)
check('Sentence task suffix placement possibilities',[len(list(permutations(['race','car','suffix']))),len(list(permutations(['race','car'])))],[6,2])
report={'status':'passed','named_checks':len(checks),'exhaustive_split_masks':cases,'checks':checks,'limits':'Finite arithmetic and model checks supplement the derivations. They do not execute racy C, device code, supplied notebooks or performance benchmarks.'}
(run/'calculation-checks.json').write_text(json.dumps(report,indent=2,default=str)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='checks'},indent=2))
