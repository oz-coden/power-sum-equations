"""Independent scope, coverage and quantifier validation for v2 map views."""
import json
from pathlib import Path
from .map_checker import check as check_map
from .subject_contract import require,parse_subject,FILTERS

AXES={'n','p','q','c','k'}


def check(view):
    require(type(view) is dict and set(view)=={'schema_version','x_axis','y_axis','x_values','y_values','fixed','domain','filters','height','quotient','split_quantifier','cells'},'View fields')
    require(view['schema_version']=='2','View version')
    require(type(view['domain']) is str and view['domain'] in ['positive','nonnegative','integer'],'View domain')
    require(type(view['quotient']) is str and view['quotient'] in ['ordered','side','storage'],'View quotient')
    xaxis,yaxis=view['x_axis'],view['y_axis'];fixed=view['fixed'];quant=view['split_quantifier']
    require(type(xaxis) is str and type(yaxis) is str and xaxis in AXES and yaxis in AXES and xaxis!=yaxis,'View axes')
    require(type(fixed) is dict and set(fixed)<=AXES and xaxis not in fixed and yaxis not in fixed,'Fixed scope')
    require(quant in [None,'exists_split','all_splits'],'Quantifier')
    declared=set(fixed)|{xaxis,yaxis}
    if quant is not None:
        require('k' in declared and not declared.intersection({'p','q'}) and declared=={'n','k','c'},'Full sign quantification scope')
    for axis,values in [(xaxis,view['x_values']),(yaxis,view['y_values'])]:
        require(type(values) is list and bool(values) and all(type(v) is int and (axis=='c' or v>=0) for v in values),'Axis value types')
        require(len(values)==len(set(values)),'Duplicate axis values')
    require(all(type(v) is int and (axis=='c' or v>=0) for axis,v in fixed.items()),'Fixed value types')
    require(len(view['x_values'])*len(view['y_values'])<=256,'View size')
    require(type(view['filters']) is dict and set(view['filters'])<=FILTERS and all(type(v) is bool for v in view['filters'].values()),'View filters')
    require(view['height'] is None or type(view['height']) is int and view['height']>=0,'View height')
    rows=view['cells'];require(type(rows) is list and len(rows)==len(view['y_values']),'Row coverage')
    checked=0
    for yy,row in zip(view['y_values'],rows):
        require(type(row) is list and len(row)==len(view['x_values']),'Column coverage')
        for xx,cell in zip(view['x_values'],row):
            params={**fixed,xaxis:xx,yaxis:yy};outside=False
            if quant is None:
                if 'k' in params:
                    if 'p' not in params and 'q' in params:params['p']=params['k']-params['q']
                    if 'q' not in params and 'p' in params:params['q']=params['k']-params['p']
                    outside=('p' in params and 'q' in params and (min(params['p'],params['q'])<0 or params['p']+params['q']!=params['k']))
                require(set(params)-{'k'}=={'n','p','q','c'},'Unbound hidden parameter')
            require(type(cell) is dict,'Cell type')
            if outside:
                require(cell=={'display':'—','status':'out_of_scope','members':[]},'Out-of-scope cell');continue
            fields={'display','existence','quantifier','cardinality_aggregated','members'} if quant else {'display','members'}
            require(set(cell)==fields and type(cell['members']) is list,'Cell fields')
            members=cell['members'];require(len(members)==params['k']+1 if quant else len(members)==1,'Member count')
            splits=[]
            for record in members:
                check_map(record);s=record['subject'];n,p,q,c,H=parse_subject(s)
                actual={'n':n,'p':p,'q':q,'c':c,'k':p+q}
                require(all(actual[k]==v for k,v in params.items()),'Parameter binding')
                require(s['domain']==view['domain'] and s['quotient']==view['quotient'] and H==view['height'],'Subject scope')
                require(s['filters']=={k:view['filters'].get(k,False) for k in FILTERS},'Predicate binding')
                splits.append((p,q));checked+=1
            if quant:
                expected={(p,params['k']-p) for p in range(params['k']+1)}
                require(len(splits)==len(set(splits)) and set(splits)==expected,'Missing or repeated sign split')
                states={r['existence'] for r in members}
                if quant=='all_splits':outcome='no' if 'no' in states else 'yes' if states=={'yes'} else 'unknown'
                else:outcome='yes' if 'yes' in states else 'no' if states=={'no'} else 'unknown'
                require(cell['quantifier']==quant and cell['existence']==outcome and cell['display']=={'yes':'可','no':'不可','unknown':'？'}[outcome] and cell['cardinality_aggregated'] is False,'Quantified conclusion')
            else:require(cell['display']==members[0]['display'],'Cell display')
    return {'valid':True,'member_records_checked':checked,'sign_split_coverage_checked':True}


if __name__=='__main__':
    import argparse
    from .certificate_checker import load_json
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('view',type=Path);args=parser.parse_args()
    print(json.dumps(check(load_json(args.view))))
