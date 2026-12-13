#!/usr/bin/env python3
"""Independent replay of narrow existence/emptiness/infinity inference certificates."""
from collections import Counter
import json,math
from .subject_contract import parse_subject,require,number,natural,power,verify_witness,FILTERS
from .local_v2_checker import check as check_local


def same(a,b):return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)


def check(cert,expected_subject):
    require(type(cert) is dict and set(cert)=={'schema_version','kind','nodes','root','generation'},'Proof fields')
    require(cert['schema_version']=='2' and cert['kind']=='guarantee-derivation','Proof semantics')
    require(type(cert['generation']) is dict and set(cert['generation'])=={'method','implementation'} and all(type(v) is str and v for v in cert['generation'].values()),'Descriptive provenance')
    parse_subject(expected_subject)
    nodes=cert['nodes'];require(type(nodes) is list and 0<len(nodes)<=64,'Proof size')
    done={}
    arities={'witness':0,'local_obstruction':0,'compose':2}
    rules={'witness','local_obstruction','exchange','pad_zero','common','scale','single','lower_degree','remove_zero','cancel','compose','scale_infinite','common_infinite','empty_by_padding','empty_by_degree','empty_exchange'}
    for node in nodes:
        require(type(node) is dict and set(node)=={'id','rule','parents','subject','parameters','claim'},'Node fields')
        key=node['id'];rule=node['rule'];s=node['subject'];params=node['parameters'];parents=node['parents']
        require(type(key) is str and key and key not in done and rule in rules,'Node ID/rule')
        n,p,q,c,H=parse_subject(s)
        require(type(parents) is list and len(parents)==arities.get(rule,1) and all(type(v) is str and v in done for v in parents),'Missing, cyclic or wrong number of parents')
        require(type(params) is dict,'Rule parameters')
        kind='exists';witness=None
        if rule=='witness':
            require(set(params)=={'witness'},'Witness parameters');x,y=verify_witness(s,params['witness']);witness=params['witness']
        elif rule=='local_obstruction':
            require(set(params)=={'certificate'},'Local parameters');lc=params['certificate']
            req={'schema_version':'2','subject':s,'modulus':lc['request']['modulus']}
            require(check_local(lc,req)['guarantee']=='local_obstruction','No local obstruction');kind='empty'
        else:
            source=done[parents[0]];a=source['subject'];an,ap,aq,ac,AH=parse_subject(a)
            if rule.startswith('empty_'):
                require(source['claim']=={'kind':'empty'},'Empty premise required');kind='empty'
                require(s['domain']==a['domain']=='nonnegative' and s['quotient']==a['quotient'] and same(s['filters'],a['filters']),'Empty transfer scope')
                if rule=='empty_by_padding':
                    require(not params and n==an and n>=1 and c==ac and p<=ap and q<=aq,'Padding contrapositive')
                    require(all(not v or k in ['nonzero','primitive'] for k,v in s['filters'].items()),'Padding does not preserve selected predicate')
                    require(AH is None or H is not None and H<=AH,'Finite empty box cannot become global')
                elif rule=='empty_by_degree':
                    require(set(params)=={'d'},'Degree parameters');d=natural(params['d']);require(1<=d<=64 and n==an*d and p==ap and q==aq and c==ac,'Degree contrapositive')
                    require(AH is None or H is not None and H**d<=AH,'Degree height containment')
                else:
                    require(not params and (n,p,q,c)==(an,aq,ap,-ac) and H==AH,'Empty exchange')
            else:
                require(source['claim']['kind'] in ['exists','infinite'],'Existence premise')
                x,y=verify_witness(a,source['claim']['witness']);en,ep,eq,ec=an,ap,aq,ac
                require(s['domain']==a['domain'],'Witness transformation domain')
                if rule=='exchange':
                    require(not params,'Exchange parameters');x,y=y,x;ep,eq,ec=aq,ap,-ac
                elif rule=='pad_zero':
                    require(set(params)=={'a','b'} and an>=1 and a['domain']!='positive','Padding assumptions')
                    aa,bb=natural(params['a']),natural(params['b']);require(aa+bb<=8,'Padding cap')
                    x,y=x+(0,)*aa,y+(0,)*bb;ep+=aa;eq+=bb
                elif rule=='common':
                    require(set(params)=={'values'} and type(params['values']) is list and len(params['values'])<=8,'Common parameters')
                    values=tuple(number(v) for v in params['values']);x,y=x+values,y+values;ep+=len(values);eq+=len(values)
                elif rule=='scale':
                    require(set(params)=={'t'},'Scale parameters');t=natural(params['t']);require(1<=t<=10**6,'Scale bound')
                    x,y=tuple(t*v for v in x),tuple(t*v for v in y);ec*=power(t,an)
                elif rule=='single':
                    require(set(params)=={'base','sign'} and type(params['sign']) is int and params['sign'] in [-1,1],'Single parameters')
                    t=number(params['base']);sign=params['sign'];ec+=sign*power(t,an)
                    if sign==1:x=x+(t,);ep+=1
                    else:y=y+(t,);eq+=1
                elif rule=='lower_degree':
                    require(set(params)=={'d'} and a['domain'] in ['positive','nonnegative'],'Degree domain')
                    d=natural(params['d']);require(1<=d<=64 and an%d==0,'Degree divisor')
                    x,y=tuple(power(v,d) for v in x),tuple(power(v,d) for v in y);en=an//d
                elif rule=='remove_zero':
                    require(not params and an>=1,'Zero removal assumptions');x,y=tuple(v for v in x if v),tuple(v for v in y if v);ep,eq=len(x),len(y)
                elif rule=='cancel':
                    require(not params,'Cancellation parameters');xx,yy=list(x),list(y)
                    for v in tuple(x):
                        if v in yy:xx.remove(v);yy.remove(v)
                    x,y=tuple(sorted(xx)),tuple(sorted(yy));ep,eq=len(x),len(y)
                elif rule=='compose':
                    require(not params,'Compose parameters');other=done[parents[1]];b=other['subject'];bn,bp,bq,bc,BH=parse_subject(b)
                    require(other['claim']['kind'] in ['exists','infinite'] and bn==an and b['domain']==a['domain'],'Compose assumptions')
                    xx,yy=verify_witness(b,other['claim']['witness']);x,y=x+xx,y+yy;ep+=bp;eq+=bq;ec+=bc
                elif rule=='scale_infinite':
                    require(not params and H is None and (an==0 or ac==0) and any((*x,*y)) and not s['filters']['primitive'],'Scaling infinity assumptions');kind='infinite'
                elif rule=='common_infinite':
                    require(set(params)=={'r'} and H is None,'Common infinity parameters');r=natural(params['r']);require(1<=r<=4,'Common count bound')
                    require(not s['filters']['cancellation_reduced'] and not s['filters']['indecomposable'],'Common infinity predicate restrictions')
                    require(not s['filters']['primitive'] or bool(ap+aq) and math.gcd(*x,*y)==1,'Primitive infinity requires primitive source')
                    x,y=x+(1,)*r,y+(1,)*r;ep+=r;eq+=r;kind='infinite'
                require((n,p,q,c)==(en,ep,eq,ec),'Wrong equation propagation')
                witness=[list(map(str,x)),list(map(str,y))];verify_witness(s,witness)
        expected={'kind':kind} if kind=='empty' else {'kind':kind,'witness':witness}
        require(same(node['claim'],expected),'False derived claim or witness')
        done[key]=node
    require(type(cert['root']) is str and cert['root'] in done,'Missing root')
    root=done[cert['root']];require(same(root['subject'],expected_subject),'Final subject not externally bound')
    return {'valid':True,'guarantee':root['claim']['kind'],'nodes_checked':len(nodes),'provenance_authenticated':False,
            'formal_verification':False,'finite_search_coverage_established':False}


if __name__=='__main__':
    import argparse
    from pathlib import Path
    from .certificate_checker import load_json
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('subject',type=Path);p.add_argument('certificate',type=Path);a=p.parse_args()
    print(json.dumps(check(load_json(a.certificate),load_json(a.subject))))
