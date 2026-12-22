#!/usr/bin/env python3
"""Offline intake and approved candidate Editor exports; no API or live account changes."""
import argparse,csv,json,re,unicodedata,sys
from pathlib import Path
from collections import Counter

def norm(s):
    return ' '.join(unicodedata.normalize('NFKC',str(s)).translate(dict.fromkeys([0x200b,0x200c,0x200d,0xfeff])).casefold().split())
def read(p):
    with open(p,encoding='utf-8-sig',newline='') as f:
        sample=f.read(8192); f.seek(0)
        try: d=csv.Sniffer().sniff(sample,delimiters=',;\t')
        except csv.Error: d=csv.excel
        r=csv.DictReader(f,dialect=d); h=r.fieldnames or []
        if not h or len(set(h))!=len(h) or any(not x for x in h): raise ValueError('Missing/duplicate headers')
        rows=list(r)
        if any(None in x or None in x.values() for x in rows): raise ValueError('Ragged rows; fix CSV')
        return h,rows

def safe(s):
    s=str(s or '')
    return "'"+s if s.lstrip().startswith(('=','+','-','@')) else s

def write(p,headers,rows,escape=True):
    with open(p,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=headers,extrasaction='ignore'); w.writeheader()
        for r in rows: w.writerow({h:safe(r.get(h,'')) if escape else r.get(h,'') for h in headers})

def jsonwrite(p,obj): Path(p).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')

def intake(a):
    h,rows=read(a.input); aliases=['keyword','search term','query','ключова дума','ключови думи']; fields={norm(x):x for x in h}
    col=a.keyword_column or next((fields[x] for x in aliases if x in fields),None)
    if col not in h: raise ValueError('Specify --keyword-column with exact header')
    reserved={'row_id','normalized','disposition','reason','source_ref','market','language'}
    if reserved.intersection(h): raise ValueError('Reserved headers present; use original source or rename explicitly')
    seen=set(); result=[]
    for i,r in enumerate(rows,2):
        k=norm(r[col]); key=(k,a.market,a.language)
        disposition,reason=('Review','SEMANTIC_REVIEW')
        if not k: disposition,reason='Reject','EMPTY_KEYWORD'
        elif key in seen: disposition,reason='Duplicate','NORMALIZED_DUPLICATE'
        if k: seen.add(key)
        result.append(dict(r,row_id=f'R{i-1:06}',normalized=k,disposition=disposition,reason=reason,source_ref=f'{Path(a.input).name}:row {i}',market=a.market,language=a.language))
    out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    write(out/'intake.csv', ['row_id','source_ref','market','language','normalized','disposition','reason']+h,result)
    jsonwrite(out/'intake_report.json',{'input_rows':len(rows),'output_rows':len(result),'dispositions':dict(Counter(r['disposition'] for r in result)),'note':'No semantic approval; metrics unchanged; inspect source for dates, currency and formatting. Raw original remains authoritative.'})
    return 0

def match_negative(neg,positive,kind):
    n,p=norm(neg).split(),norm(positive).split()
    if not n:return False
    if kind=='Negative exact':return n==p
    if kind=='Negative phrase':return any(p[i:i+len(n)]==n for i in range(len(p)-len(n)+1))
    return all(Counter(p)[t]>=c for t,c in Counter(n).items())

def plain(s): return bool(s.strip()) and not s.lstrip().startswith(('=','+','-','@','[','"')) and not s.rstrip().endswith((']','"')) and not any(c in s for c in '\r\n\t')
def editor(a):
    h,rows=read(a.input); required={'row_id','keyword','campaign','ad_group','match_type','approved','ppc_eligible','disposition','market','language'}
    if not required.issubset(h):raise ValueError('Missing master fields: '+', '.join(sorted(required-set(h))))
    out=Path(a.out); out.mkdir(parents=True,exist_ok=True)
    # Prevent stale imports after failed rerun.
    for f in ('editor_positives.csv','editor_negatives_campaign.csv','editor_negatives_ad_group.csv'):
        if (out/f).exists(): (out/f).unlink()
    issues=[]; pos=[]; neg=[]; keys=set(); ids=set(); skipped=0; nskip=0
    def flag(id,reason):issues.append({'row_id':id,'issue':reason})
    for r in rows:
        id=r['row_id']; k=r['keyword']; c=r['campaign']; g=r['ad_group']; m=r['match_type']
        if not id or id in ids:flag(id,'Blank or duplicate row_id')
        ids.add(id)
        if r['approved']!='Yes': skipped+=1; continue
        if r['disposition']!='Keep' or r['ppc_eligible']!='Yes': flag(id,'Approved but not PPC eligible / Keep'); continue
        if not all(plain(x) for x in (k,c,g)) or m not in ('Broad','Phrase','Exact') or not r['market'] or not r['language']:
            flag(id,'Invalid positive text, scope, market, language or match type');continue
        key=(norm(c),norm(g),norm(k),m)
        if key in keys:flag(id,'Duplicate positive composite key');continue
        keys.add(key);pos.append({'Campaign':c,'Ad Group':g,'Keyword':k,'Match type':m,'Status':'Paused'})
    if a.negatives:
        nh,nrows=read(a.negatives); nr={'negative_id','keyword','scope','campaign','ad_group','match_type','approved','reason'}
        if not nr.issubset(nh):raise ValueError('Missing negatives fields: '+', '.join(sorted(nr-set(nh))))
        seen=set()
        for r in nrows:
            if r['approved']!='Yes':nskip+=1;continue
            id=r['negative_id'];k,c,g,m,scope=[r[x] for x in ('keyword','campaign','ad_group','match_type','scope')]
            if not all(plain(x) for x in (k,c)) or scope not in ('Campaign','Ad Group') or (scope=='Ad Group' and not plain(g)) or (scope=='Campaign' and g) or m not in ('Negative broad','Negative phrase','Negative exact') or not r['reason'].strip():flag(id,'Invalid negative or unsupported scope');continue
            key=(norm(c),norm(g),norm(k),m)
            if key in seen:flag(id,'Duplicate negative');continue
            seen.add(key)
            for p in pos:
                if norm(p['Campaign'])==norm(c) and (scope=='Campaign' or norm(p['Ad Group'])==norm(g)) and match_negative(k,p['Keyword'],m):flag(id,'Potential negative conflict: '+p['Keyword'])
            neg.append({'Campaign':c,'Ad Group':g,'Keyword':k,'Match type':m,'scope':scope})
    # Account export is required for production; preview is intentionally named candidate.
    if a.account_export:
        eh,existing=read(a.account_export); req={'Campaign','Ad Group','Keyword','Match type'}
        if not req.issubset(eh):raise ValueError('Account keyword export requires Campaign, Ad Group, Keyword, Match type')
        ekeys={(norm(x['Campaign']),norm(x['Ad Group']),norm(x['Keyword']),norm(x['Match type'])) for x in existing}
        groups={(norm(x['Campaign']),norm(x['Ad Group'])) for x in existing if x['Ad Group']}
        campaigns={x[0] for x in groups}
        for p in pos:
            ck=(norm(p['Campaign']),norm(p['Ad Group']),norm(p['Keyword']),norm(p['Match type']))
            if ck in ekeys:flag(p['Keyword'],'Existing keyword would be edited, not added')
            if ck[:2] not in groups:flag(p['Keyword'],'Destination group absent from keyword export')
        for n in neg:
            nc,ng=norm(n['Campaign']),norm(n['Ad Group'])
            if nc not in campaigns or (ng and (nc,ng) not in groups):flag(n['Keyword'],'Negative scope absent from account export')
            for x in existing:
                if norm(x['Match type']).startswith('negative'):continue
                if norm(x['Campaign'])==nc and (not ng or norm(x['Ad Group'])==ng) and match_negative(n['Keyword'],x['Keyword'],n['Match type']):flag(n['Keyword'],'Potential existing positive conflict: '+x['Keyword'])
            if (nc,ng,norm(n['Keyword']),norm(n['Match type'])) in ekeys:flag(n['Keyword'],'Existing negative duplicate')
    write(out/'qa.csv',['row_id','issue'],issues)
    jsonwrite(out/'editor_report.json',{'input_positive_rows':len(rows),'unapproved_skipped':skipped,'negative_unapproved_skipped':nskip,'candidate_positives':len(pos),'candidate_negatives':len(neg),'blockers':len(issues),'account_keyword_export_checked':bool(a.account_export),'status':'BLOCKED' if issues else 'CANDIDATE_PREVIEW','limitations':'Lexical conflict check only; confirm negative scopes and full existing negatives, account settings and destination in Editor. No live import or post.'})
    if issues:return 2
    ph=['Campaign','Ad Group','Keyword','Match type'];write(out/'editor_positives.csv',ph+['Status'],pos,False)
    for scope,suffix in [('Campaign','campaign'),('Ad Group','ad_group')]:write(out/f'editor_negatives_{suffix}.csv',ph,[x for x in neg if x['scope']==scope],False)
    return 0

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    i=sub.add_parser('intake');i.add_argument('input');i.add_argument('--out',required=True);i.add_argument('--market',required=True);i.add_argument('--language',required=True);i.add_argument('--keyword-column')
    e=sub.add_parser('editor');e.add_argument('input');e.add_argument('--negatives');e.add_argument('--account-export');e.add_argument('--out',required=True)
    a=p.parse_args()
    try:return intake(a) if a.cmd=='intake' else editor(a)
    except (ValueError,OSError,csv.Error) as ex:print('ERROR:',ex,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
