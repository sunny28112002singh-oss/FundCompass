#!/usr/bin/env python3
"""Free, documented TigZig API; private research output. Never fetch an unlicensed index."""
import csv, gzip, io, json, math, os, pathlib, time, datetime as dt, calendar, collections, concurrent.futures, urllib.request, urllib.error, urllib.parse, statistics, argparse
ROOT=pathlib.Path(__file__).resolve().parents[1]
BASE='https://api.tigzig.com/mf/v1'
H={'3M':3,'6M':6,'1Y':12,'3Y':36,'5Y':60}
CAT={'Large Cap Fund':'Large Cap','Mid Cap Fund':'Mid Cap','Small Cap Fund':'Small Cap','Flexi Cap Fund':'Flexi Cap','Multi Cap Fund':'Multi Cap','Large & Mid Cap Fund':'Large & Mid Cap','Focused Fund':'Focused','Value Fund':'Value','Contra Fund':'Contra','Dividend Yield Fund':'Dividend Yield','ELSS':'ELSS','ELSS- Tax Saver Fund':'ELSS','Sectoral/Thematic':'Sectoral / Thematic','Sectoral Fund':'Sectoral / Thematic','Thematic Fund':'Sectoral / Thematic','Index Funds':'Index'}
def date(s): return dt.date.fromisoformat(s)
def target(end,months):
    i=end.year*12+end.month-1-months
    y,m=divmod(i,12); m+=1
    return dt.date(y,m,min(end.day,calendar.monthrange(y,m)[1]))
def n(x):
    try:
        v=float(x);return v if math.isfinite(v) and v>0 else None
    except (ValueError,TypeError):return None
def truth(x):return str(x).lower()=='true'
def norm(s):return ' '.join(s.casefold().split())
def is_tri(s):return 'tri' in norm(s).split() or 'total return' in norm(s)
def get(url, timeout=100):
    for attempt in range(3):
        try:
            req=urllib.request.Request(url,headers={'User-Agent':'FundCompass-research/2.0','Accept-Encoding':'gzip'})
            with urllib.request.urlopen(req,timeout=timeout) as r:
                raw=r.read()
                if raw[:2]==b'\x1f\x8b' and not url.endswith('.gz'):raw=gzip.decompress(raw)
                return raw
        except (OSError,urllib.error.HTTPError) as e:
            if attempt==2:raise
            wait=2**attempt*3
            if isinstance(e,urllib.error.HTTPError):
                if e.code not in (429,500,502,503,504):raise
                try:wait=max(wait,int(e.headers.get('Retry-After',0)))
                except ValueError:pass
            
            if wait>120:raise RuntimeError("Provider requested long retry delay; defer to next scheduled run") from e
            time.sleep(wait)
def table(raw):return list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
def metadata(master,details):
    d={r['scheme_code']:r for r in details if r['source']=='MF'}
    rows=[]
    for m in master:
        if m['source']!='MF' or not truth(m['is_active']) or m['scheme_type']!='Open Ended Schemes' or m['scheme_plan']!='Direct' or m['scheme_option']!='Growth' or m['category_sub'] not in CAT:continue
        a=d.get(m['scheme_code'],{});cat=CAT[m['category_sub']]
        # Equity-only universe: retain index only when an explicitly domestic equity index is recognizable.
        b=a.get('ssd_benchmark_tier1_std',''); daily=a.get('amfi_daily_benchmark','')
        if cat=='Index':
            s=norm(b+' '+m['scheme_name'])
            if not any(k in s for k in ['nifty','sensex','bse']) or any(k in s for k in ['gold','silver','gilt','bond','liquid','debt','overnight','money market','credit','treasury','government security','g-sec','gsec','sdl','nasdaq','s&p 500','msci','global','international']):continue
        elif m['category_group_clean']!='Equity Scheme':continue
        am=n(a.get('amfi_daily_fund_aum_cr_all_plans'))
        ad=a.get('amfi_daily_aum_date','')
        if a.get('amfi_daily_aum_flag','').strip():am=None
        if not a.get('amfi_ssd_fund_id'):am=None
        mapping=bool(b and daily and norm(b)==norm(daily) and is_tri(b) and a.get('ssd_benchmark_tier1_filed') and a.get('amfi_daily_benchmark_filed'))
        rows.append({'code':m['scheme_code'],'name':m['scheme_name'],'house':m['amc'],'category':cat,'fundId':a.get('amfi_ssd_fund_id',''),'aum':am,'aumDate':ad if am else None,'benchmark':b or daily or None,'benchmarkFiled':a.get('ssd_benchmark_tier1_filed') or None,'benchmarkDaily':a.get('amfi_daily_benchmark_filed') or None,'mappingMatch':mapping,'mappingDate':(a.get('ssd_doc_date') or '')[:10] or None,'navDate':m['nav_date'],'latestNav':n(m['nav']),'firstDate':m['first_date']})
    # Never count multiple active direct-growth codes of a single fund as distinct when identity is ambiguous.
    counts=collections.Counter(r['fundId'] for r in rows if r['fundId'])
    for r in rows:
        if counts[r['fundId']]>1:r['aum']=None;r['aumDate']=None;r['aumIssue']='Multiple direct-growth codes share fund identifier; review required'
    return rows
def fetch_batch(codes,end,cache):
    ids=','.join(codes); start=(target(end,60)-dt.timedelta(days=7)).isoformat()
    url=f'{BASE}/nav?schemes={ids}&since={start}&to={end.isoformat()}'
    import hashlib
    key=hashlib.sha256(url.encode()).hexdigest()[:20]; p=cache/(key+'.json')
    if p.exists() and time.time()-p.stat().st_mtime<21600:raw=p.read_bytes()
    else:
        raw=get(url);json.loads(raw);p.write_bytes(raw)
    obj=json.loads(raw); out={}
    if not isinstance(obj.get('schemes'),list):
        if len(codes)==1 and 'data' in obj:obj={'schemes':[obj]}
        else:raise ValueError('Unexpected NAV API result')
    for x in obj['schemes']:
        code=str(x['scheme_code'])
        if code not in codes:raise ValueError('Unexpected scheme code')
        series={}; invalid=set()
        for v in x['data']:
            ds=v['date']; date(ds); value=n(v['nav'])
            if value is None:invalid.add(ds)
            elif ds in series and series[ds]!=value:invalid.add(ds)
            else:series[ds]=value
        days=sorted(series)
        for left,right in zip(days,days[1:]):
            ratio=series[right]/series[left]
            if ratio>=2 or ratio<=0.5:invalid.add(right)
        out[code]=(series,invalid)
    return out
def metrics(series,invalid,end,first,tri=None,review_from=None):
    o={}
    for h,months in H.items():
        t=target(end,months)
        e=end.isoformat()
        possible=[d for d in series if t-dt.timedelta(days=7)<=date(d)<=t and (tri is None or d in tri)]
        if e not in series or (tri is not None and e not in tri):o[h]={'reason':'No shared end observation'};continue
        if not possible:o[h]={'reason':'No start observation within seven days'};continue
        s=max(possible)
        if review_from and s<review_from:o[h]={'reason':'Before reviewed benchmark continuity'};continue
        if any(s<=d<=e for d in invalid):o[h]={'reason':'NAV discontinuity or invalid value requires review'};continue
        days=(end-date(s)).days; power=1 if months<12 else 365.2425/days
        v=(pow(series[e]/series[s],power)-1)*100
        out={'start':s,'end':e,'return':v,'unit':'Absolute' if months<12 else 'CAGR','navStart':series[s],'navEnd':series[e]}
        if tri is not None:
            br=(pow(tri[e]/tri[s],power)-1)*100;out.update(benchmarkReturn=br,excess=v-br,triStart=tri[s],triEnd=tri[e])
        o[h]=out
    return o
def build(args):
    cache=pathlib.Path(args.cache);cache.mkdir(parents=True,exist_ok=True)
    for stale in cache.glob("*.json"):
        if time.time()-stale.stat().st_mtime>2*86400:stale.unlink()
    master=table(pathlib.Path(args.master).read_bytes() if args.master else get(BASE+'/download/amfi_nav_master_latest.csv'))
    dr=pathlib.Path(args.details).read_bytes() if args.details else get(BASE+'/download/scheme_details_latest.csv.gz')
    details=table(gzip.decompress(dr) if dr[:2]==b'\x1f\x8b' else dr)
    rows=metadata(master,details)
    end=date(collections.Counter(r['navDate'] for r in rows if r['navDate']).most_common(1)[0][0])
    aumdate=collections.Counter(r['aumDate'] for r in rows if r['aumDate']).most_common(1)[0][0]
    if not rows or len(rows)<100:raise ValueError('Unusually small universe; abort')
    if (dt.date.today()-end).days>7 or (dt.date.today()-date(aumdate)).days>7 or date(aumdate)>end:raise ValueError('Stale or inconsistent source dates')
    codes=[x['code'] for x in rows]; batches=[codes[i:i+50] for i in range(0,len(codes),50)]
    histories={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures={pool.submit(fetch_batch,b,end,cache):b for b in batches}
        for fu in concurrent.futures.as_completed(futures):
            histories.update(fu.result());print('NAV histories fetched:',len(histories),'/',len(codes),flush=True)
    if len(histories)<.95*len(codes):raise ValueError('Too many missing NAV histories')
    # Optional separately authorized TRI JSON keyed by exact standardized name, scheme-specific comparableFrom.
    approved=json.loads(pathlib.Path(args.tri).read_text()) if args.tri else None
    if approved and not (approved.get('rightsConfirmed') is True and approved.get('source') and approved.get('series') and approved.get('reviewedSchemes')):raise ValueError('TRI source, rights, observations, review required')
    for r in rows:
        series,invalid=histories.get(r['code'],({},set()))
        r['metrics']=metrics(series,invalid,end,r['firstDate'])
        r['triMetrics']={h:{'reason':'Authorized matched TRI history and continuity review not supplied'} for h in H}
        if approved and r['mappingMatch']:
            review=approved['reviewedSchemes'].get(r['code'],{})
            if review.get('benchmark')==r['benchmark'] and review.get('comparableFrom'):
                date(review['comparableFrom'])
                raw=approved['series'].get(r['benchmark'],{})
                tri={d:n(v) for d,v in raw.items() if n(v) and date(d)}
                if tri:r['triMetrics']=metrics(series,invalid,end,r['firstDate'],tri,review['comparableFrom'])
        if r['aumDate']!=aumdate:r['aum']=None;r['aumDate']=None;r['aumIssue']='AUM report date differs from active universe or was missing/flagged'
    result={'schemaVersion':2,'asOf':end.isoformat(),'aumAsOf':aumdate,'generatedAt':dt.datetime.now(dt.timezone.utc).isoformat(),'sources':[{'name':'TigZig / AMFI NAV and scheme master','url':BASE+'/download/amfi_nav_master_latest.csv'},{'name':'TigZig / AMFI daily AUM and filed scheme benchmarks','url':BASE+'/download/scheme_details_latest.csv.gz'},{'name':'TigZig / AMFI NAV history','url':BASE+'/nav'}]+([{'name':'Authorized TRI','url':approved['source']}] if approved else []),'benchmarkSource':approved['source'] if approved else None,'schemes':rows}
    if sum(any('return' in m for m in r['metrics'].values()) for r in rows)<.8*len(rows):raise ValueError('Insufficient return coverage; abort')
    out=pathlib.Path(args.out);out.parent.mkdir(parents=True,exist_ok=True);tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')));tmp.replace(out)
    print('Published',len(rows),'schemes',end,aumdate,'valid AUM',sum(r['aum'] is not None for r in rows),'matching TRI names',sum(r['mappingMatch'] for r in rows),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--master');p.add_argument('--details');p.add_argument('--tri');p.add_argument('--cache',default=str(ROOT/'.private-cache'));p.add_argument('--out',default=str(ROOT/'data/market.json'));build(p.parse_args())
