from pathlib import Path
from itertools import accumulate,product
from functools import reduce
import json,operator,math

run=Path('/home/matteo/Documents/obsidian/outputs/aapp-second-half-notes-2026-11-14')
results=[]
def check(name,actual,expected):
    okay=actual==expected
    results.append({'check':name,'passed':okay,'actual':actual,'expected':expected})
    assert okay,(name,actual,expected)
def alias(a):
    a=a.copy()
    for i in range(len(a)-1):a[i+1]=a[i]+1
    return a
check('Aliasing main sequential trace',alias([1,10,100,1000]),[1,2,3,4])
check('Aliasing main simultaneous old reads',[1]+[x+1 for x in [1,10,100]],[1,2,11,101])
check('Aliasing practice sequential trace',alias([2,20,200,2000]),[2,3,4,5])
check('Aliasing practice simultaneous old reads',[2]+[x+1 for x in [2,20,200]],[2,3,21,201])
check('Two independent compute tasks with overhead',max(10,10)+15,25)
parents={'T1':[],'T2':[],'T3':[],'T4':['T1','T2'],'T5':['T2','T3']}
depth={}
for task,deps in parents.items():depth[task]=1+max([depth[d] for d in deps],default=0)
check('Task-graph unit work and depth',[len(parents),max(depth.values())],[5,2])
check('Pipeline sequential and overlapped times',[10*4*3,(10+4-1)*3],[120,39])
check('PCAM message batching example',[10*(5+.01*10),5+.01*100],[51,6])
check('PCAM batching practice',[20*(5+.01*50),5+.01*1000],[110,15])
check('Grid task counts and boundary ratios',[(64//4)**2,(64//8)**2,4*4/4**2,4*8/8**2],[256,64,1,.5])
a,b=0,1
pairs=[[a,b]]
for k in range(6):
    a,b=b,a+b;pairs.append([a,b])
check('Fibonacci pair invariant trace',pairs,[[0,1],[1,1],[1,2],[2,3],[3,5],[5,8],[8,13]])
a=[1,10,100,1000,10000,100000]
for i in range(2,6):a[i-2]=a[i]+100
check('Distance-two anti-dependence trace',a,[200,1100,10100,100100,10000,100000])
a=[1,10,100,1000,10000,100000]
a[2]=a[4]+100;a[0]=a[2]+100
check('Bad schedule reads overwritten input',a[0],10200)
check('Ten residue-class chains',[len(range(r,100,10)) for r in range(10)],[10]*10)
check('Independent assignments per worker',[200//4,200//50],[50,4])
check('Three-map arithmetic intensity',[3/(6*4),3/(2*4)],[.125,.375])
check('Cache-fusion working-set KiB',4*1024*4/1024,16)
check('Four-map practice bytes per element',[4*2*4,2*4],[32,8])
x=[2,4,2,1,8,3,9,5,5,1,2,1]
y=[3,7,0,1,4,0,0,4,5,3,1,0]
check('Corrected SAXPY entire slide vector',[4*u+v for u,v in zip(x,y)],[11,23,8,5,36,12,36,24,25,7,9,4])
check('SAXPY source mismatch at zero-based indices 7 and 8',[4*x[i]+y[i] for i in [7,8]],[24,25])
x=[1,2,5,4,9,7,0,1]
inclusive=list(accumulate(x));exclusive=[0]+inclusive[:-1]
check('Sequential and inclusive-scan slide trace',inclusive,[1,3,8,12,21,28,28,29])
check('Exclusive-scan slide trace',exclusive,[0,1,3,8,12,21,28,28])
level=[sum(x[i:i+2]) for i in range(0,8,2)]
check('Reduction pair summaries',level,[3,9,16,1])
level=[sum(level[i:i+2]) for i in range(0,4,2)]
check('Reduction half summaries and total',[level,sum(level)],[[12,17],29])
check('Dot-product original example',sum(a*b for a,b in zip([1,2,3,4],[2,0,-1,3])),11)
L=float(2**60)
check('Floating-point nonassociativity example',[(L+(-L))+1,L+((-L)+1)],[1.0,0.0])
flags=[1,0,1,1,0,1]
offset=[0]+list(accumulate(flags))[:-1]
check('Compaction exclusive offsets',offset,[0,1,1,2,3,3])
check('Compaction unique ordered destinations',[offset[i] for i,f in enumerate(flags) if f],[0,1,2,3])
check('Compaction total',offset[-1]+flags[-1],4)
check('Maximum-scan slide trace',list(accumulate([1,4,0,2,7,2,4,3],max)),[1,4,4,4,7,7,7,7])
check('Negative maximum practice',list(accumulate([-5,-2,-9,-1],max)),[-5,-2,-2,-1])
check('Tiled-scan incoming offsets',[0]+list(accumulate([3,9,16,1]))[:-1],[0,3,12,28])
check('Tiled-scan practice totals',[sum([3,1,4,1,5,9][i:i+2]) for i in range(0,6,2)],[4,5,14])
check('Tiled-scan practice inclusive',list(accumulate([3,1,4,1,5,9])),[3,4,8,9,14,23])
check('Indexed gather example',[["A","B","C","D","E","F"][i] for i in [1,5,1]],["B","F","B"])

# Independently exercise the ordered tree/carry invariant with noncommutative concatenation.
def tree_scan(values,incoming=''):
    if len(values)==1:return [incoming]
    middle=len(values)//2
    return tree_scan(values[:middle],incoming)+tree_scan(values[middle:],incoming+''.join(values[:middle]))
checked=0
for length in range(1,7):
    for values in product(['A','B','C'],repeat=length):
        assert tree_scan(values)==[''.join(values[:i]) for i in range(length)]
        checked+=1
check('Ordered noncommutative tree/carry cases',checked,sum(3**n for n in range(1,7)))
report={'status':'passed','named_checks':len(results),'noncommutative_cases':checked,'checks':results,'scope':'Arithmetic and finite invariant checks of examples written in the notes. They supplement the derivations; they are not benchmark or device-code execution.'}
(run/'calculation-checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='checks'},indent=2))
