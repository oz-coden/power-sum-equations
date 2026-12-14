"""Deterministic, small proof examples for the independent inference checker."""
from powersum.v2 import Equation as E,Subject as S
from operations.inference import node,certificate
from powersum.local_v2 import generate,request_for


def examples():
    output={}
    source=S(E(2,2,1),primitive=True)
    seed=node('seed',source,parameters={'witness':[['3','4'],['5']]})
    output['witness']=certificate([seed])
    cases=[('exchange',S(E(2,1,2)),'exchange',{}),
           ('zero-padding',S(E(2,3,1)),'pad_zero',{'a':1,'b':0}),
           ('common-addition',S(E(2,3,2)),'common',{'values':['2']}),
           ('scaling',S(E(2,2,1)),'scale',{'t':2}),
           ('single-addition',S(E(2,3,1,1)),'single',{'base':'1','sign':1}),
           ('scaling-infinity',S(E(2,2,1)),'scale_infinite',{})]
    for name,target,rule,params in cases:output[name]=certificate([seed,node('target',target,rule,['seed'],params,[seed])])
    padded=node('padded',S(E(2,3,1)),'pad_zero',['seed'],{'a':1,'b':0},[seed])
    output['zero-removal']=certificate([seed,padded,node('target',S(E(2,2,1)),'remove_zero',['padded'],{},[seed,padded])])
    common=node('common',S(E(2,3,2)),'common',['seed'],{'values':['2']},[seed])
    output['cancellation']=certificate([seed,common,node('target',S(E(2,2,1)),'cancel',['common'],{},[seed,common])])
    square=node('square',S(E(2,1,0,4)),parameters={'witness':[['2'],[]]})
    output['composition']=certificate([seed,square,node('target',S(E(2,3,1,4)),'compose',['seed','square'],{},[seed,square])])
    one=node('one',S(E(3,1,0,1),primitive=True),parameters={'witness':[['1'],[]]})
    output['common-infinity']=certificate([one,node('target',S(E(3,2,1,1),primitive=True),'common_infinite',['one'],{'r':1},[one])])
    high=node('high',S(E(4,1,0,16)),parameters={'witness':[['2'],[]]})
    output['degree-lowering']=certificate([high,node('target',S(E(2,1,0,16)),'lower_degree',['high'],{'d':2},[high])])
    empty_subject=S(E(3,3,0,4));local=generate(request_for(empty_subject,9))
    empty=node('empty',empty_subject,'local_obstruction',parameters={'certificate':local})
    output['local-obstruction']=certificate([empty])
    for name,target,rule,params in [('empty-padding-contrapositive',S(E(3,2,0,4)),'empty_by_padding',{}),
                                    ('empty-degree-contrapositive',S(E(6,3,0,4)),'empty_by_degree',{'d':2}),
                                    ('empty-exchange',S(E(3,0,3,-4)),'empty_exchange',{})]:
        output[name]=certificate([empty,node('target',target,rule,['empty'],params,[empty])])
    finite=S(E(2,1,0,4),height=1)
    output['finite-local-obstruction']=certificate([node('finite',finite,'local_obstruction',parameters={'certificate':generate(request_for(finite,5))})])
    zero=node('empty',S(E(0,0,0)),parameters={'witness':[[],[]]})
    output['degree-zero-single']=certificate([zero,node('target',S(E(0,1,0,1)),'single',['empty'],{'base':'0','sign':1},[zero])])
    chain=[high]
    chain.append(node('pad',S(E(4,2,0,16)),'pad_zero',['high'],{'a':1,'b':0},chain))
    chain.append(node('lower',S(E(2,2,0,16)),'lower_degree',['pad'],{'d':2},chain))
    chain.append(node('exchange',S(E(2,0,2,-16)),'exchange',['lower'],{},chain))
    chain.append(node('target',S(E(2,1,2,-15)),'single',['exchange'],{'base':'1','sign':1},chain))
    output['multi-rule-chain']=certificate(chain)
    return output
