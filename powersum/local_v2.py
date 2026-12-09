"""Version 2 local certificates: residue, gcd, and nonzero-flag reachability."""
from math import gcd
from .v2 import Subject, integer


def request_for(subject,modulus):
    if type(subject) is not Subject:raise ValueError('Version 2 subject required')
    integer(modulus,'modulus',2)
    if modulus>512 or subject.equation.n>64 or subject.equation.k>8:raise ValueError('Local reference resource cap')
    return {'schema_version':'2','subject':subject.to_dict(),'modulus':modulus}


def validate_request(request):
    if type(request) is not dict or set(request)!={'schema_version','subject','modulus'} or request['schema_version']!='2':raise ValueError('Local request fields/version')
    s=Subject.from_dict(request['subject'])
    if request!=request_for(s,request['modulus']):raise ValueError('Noncanonical local request')
    return s


def options(subject,m):
    """(residue, is_nonzero) options; residue zero can have two distinct flags."""
    e=subject.equation;H=subject.height
    if H is None:
        return [[r,1] for r in range(m)] if e.domain=='positive' else [[0,0]]+[[r,1] for r in range(m)]
    lo=1 if e.domain=='positive' else 0 if e.domain=='nonnegative' else -H
    out=[]
    for r in range(m):
        first=lo+(r-lo)%m
        if first>H:continue
        if r==0 and lo<=0<=H:out.append([0,0])
        if first!=0 or first+m<=H:out.append([r,1])
    return sorted(out)


def generate(request):
    s=validate_request(request);e=s.equation;m=request['modulus']
    opts=options(s,m);states={(0,m,0)};layers=[[[0,m,0]]];images=[];work=0
    for i in range(e.k):
        sign=1 if i<e.p else -1
        image=sorted({(sign*pow(r,e.n,m)%m,gcd(r,m),b) for r,b in opts})
        work+=len(states)*len(image)
        if work>3_000_000:raise ValueError('Local transition cap')
        states={((v+a)%m,gcd(g,h),b|d) for v,g,b in states for a,h,d in image}
        images.append([list(v) for v in image]);layers.append([list(v) for v in sorted(states)])
    admissible=sorted({v for v,g,b in states if (not s.primitive or g==1) and (not s.nonzero or b==1)})
    return {'schema_version':'2','kind':'residue-gcd-nonzero','request':request,
            'evidence':{'coordinate_options':opts,'images':images,'layers':layers},
            'condition':{'admissible_targets':admissible,'target_feasible':e.c%m in admissible},
            'generation':{'method':'set convolution','implementation':'powersum/local_v2.py'}}
