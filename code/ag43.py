# Points of AG(4,3) as tuples mod 3; caps.
import itertools
P=[tuple(v) for v in itertools.product(range(3),repeat=4)]
def add(u,v): return tuple((a+b)%3 for a,b in zip(u,v))
def neg(u): return tuple((-a)%3 for a in u)
def third(u,v): return tuple((-a-b)%3 for a,b in zip(u,v))
def is_cap(C):
    S=set(C)
    if len(S)!=len(C): return False
    L=list(C)
    for i in range(len(L)):
        for j in range(i+1,len(L)):
            if third(L[i],L[j]) in S: return False
    return True
def ext(C):
    S=set(C); bad=set(S)
    L=list(C)
    for i in range(len(L)):
        for j in range(i+1,len(L)): bad.add(third(L[i],L[j]))
    return [p for p in P if p not in bad]
