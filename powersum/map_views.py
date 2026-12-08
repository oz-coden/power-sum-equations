"""Two-parameter slices with explicit hidden parameters and split quantifiers."""
from .v2 import Equation,Subject,integer
from .maps import query

AXES={'n','p','q','c','k'}


def slice_map(x_axis,y_axis,x_values,y_values,*,fixed,filters=None,domain='nonnegative',quotient='ordered',height=None,split_quantifier=None):
    if x_axis not in AXES or y_axis not in AXES or x_axis==y_axis or set(fixed)-AXES or x_axis in fixed or y_axis in fixed:raise ValueError('Invalid or conflicting axes')
    if len(x_values)*len(y_values)>256:raise ValueError('Static slice cap')
    if split_quantifier not in (None,'exists_split','all_splits'):raise ValueError('Unknown split quantifier')
    cells=[]
    for y in y_values:
        row=[]
        for x in x_values:
            values=dict(fixed,**{x_axis:x,y_axis:y});members=[];outside=False
            if 'k' in values:
                k=integer(values['k'],'k',0)
                if 'p' in values and 'q' in values:outside=values['p']+values['q']!=k
                elif 'p' in values:values['q']=k-values['p'];outside=values['q']<0
                elif 'q' in values:values['p']=k-values['q'];outside=values['p']<0
                elif split_quantifier:
                    if set(values)-{'k'}!={'n','c'}:raise ValueError('Hidden parameters require fixed values')
                    for p in range(k+1):members.append(query(Subject(Equation(values['n'],p,k-p,values['c'],domain),height,quotient,**(filters or {}))))
                else:raise ValueError('Omitted sign split requires explicit quantification')
            if outside:row.append({'display':'—','status':'out_of_scope','members':[]});continue
            if not members:
                if set(values)-{'k'}!={'n','p','q','c'}:raise ValueError('All hidden parameters must be fixed')
                members=[query(Subject(Equation(*(values[t] for t in ('n','p','q','c')),domain),height,quotient,**(filters or {})))]
            if split_quantifier:
                states=[v['existence'] for v in members]
                if split_quantifier=='exists_split':state='yes' if 'yes' in states else 'no' if all(v=='no' for v in states) else 'unknown'
                else:state='no' if 'no' in states else 'yes' if all(v=='yes' for v in states) else 'unknown'
                symbol={'yes':'可','no':'不可','unknown':'？'}[state]
                row.append({'display':symbol,'existence':state,'quantifier':split_quantifier,'cardinality_aggregated':False,'members':members})
            else:row.append({'display':members[0]['display'],'members':members})
        cells.append(row)
    return {'schema_version':'2','x_axis':x_axis,'y_axis':y_axis,'x_values':x_values,'y_values':y_values,
            'fixed':fixed,'domain':domain,'filters':filters or {},'height':height,'quotient':quotient,
            'split_quantifier':split_quantifier,'cells':cells}


def markdown(view):
    lines=['| '+view['y_axis']+' / '+view['x_axis']+' | '+' | '.join(map(str,view['x_values']))+' |',
           '|---|'+'---|'*len(view['x_values'])]
    for y,row in zip(view['y_values'],view['cells']):lines.append('| '+str(y)+' | '+' | '.join(cell['display'] for cell in row)+' |')
    return '\n'.join(lines)+'\n'
