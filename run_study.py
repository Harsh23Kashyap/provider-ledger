"""One full-checksummed hosting transfer, then the frozen accounting audit."""
from pathlib import Path
from urllib.request import Request,urlopen
from collections import Counter
import gzip,hashlib,io,json,shutil,sys,time,traceback,platform,sqlite3
from stream_store import CheckedStream,initialize,ingest,country_origins,coverage
from accounting import summarize,primary
R=Path(__file__).resolve().parent

def run(out):
 out.mkdir(exist_ok=False)
 manifest=json.loads((R/'STUDY_INPUTS.json').read_text());countries=[x['country'] for x in json.loads((R/'source-country-inventory.json').read_text())['countries']]
 assert len(countries)==len(set(countries))==150
 frozen=json.loads((R/'FREEZE.json').read_text())
 for name,digest in frozen['files'].items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
 available=shutil.disk_usage(out).free
 assert available>=6*1024**3,'Need6GiBfreeforboundedstore; no fullCSVcopy'
 (out/'started.json').write_text(json.dumps({'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'available_disk_bytes':available,'budget_seconds':18000,'store_limit_bytes':4*1024**3,'reserve_bytes':2*1024**3,'source':manifest['url'],'whole_file_required':True,'python':sys.version,'platform':platform.platform(),'sqlite_version':sqlite3.sqlite_version},indent=2)+'\n')
 db=initialize(out/'selected.sqlite')
 try:
  with urlopen(Request(manifest['url'],headers={'Accept-Encoding':'identity'}),timeout=60) as response:
   assert response.status==200 and response.headers.get('Content-Range') is None,'Require full HTTP200source'
   if response.headers.get('Content-Length'):assert int(response.headers['Content-Length'])==manifest['bytes']
   stream=CheckedStream(response,out,max_seconds=18000,min_free=2*1024**3,max_bytes=manifest['bytes'])
   counts=ingest(io.TextIOWrapper(io.BufferedReader(stream,buffer_size=256*1024),encoding='utf-8',newline=''),db,set(countries),manifest['header'])
   assert stream.bytes==manifest['bytes'],'Truncated source'
   assert stream.md5.hexdigest()==manifest['md5'],'Source MD5 mismatch'
   receipt={'bytes':stream.bytes,'md5':stream.md5.hexdigest(),'sha256':stream.sha256.hexdigest(),'full_file_verified':True,'source':manifest['url'],'counts':counts}
  (out/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
  results={};cover={};exposure={};totals={};rows=0
  with gzip.open(out/'origin-evidence.jsonl.gz','wt',encoding='utf-8',newline='\n') as evidence:
   for country in countries:
    origins=country_origins(db,country);cover[country]=coverage(db,country);results[country]=summarize(origins)
    any_count=Counter();sole_count=Counter()
    for origin,providers in sorted(origins.items()):
     token=hashlib.sha256((country+'\0'+origin).encode()).hexdigest()
     evidence.write(json.dumps({'country':country,'origin_sha256':token,'providers':providers},separators=(',',':'))+'\n');rows+=1
     for provider in providers:any_count[provider]+=1
     if len(providers)==1:sole_count[next(iter(providers))]+=1
    exposure[country]={'eligible_origins':len(origins),'providers':{p:{'any_observed_provider_origins':n,'sole_observed_provider_origins':sole_count[p]} for p,n in sorted(any_count.items())}}
    totals[country]={'eligible_origins':len(origins),'multihomed_origins':sum(len(p)>1 for p in origins.values()),'origin_observation_counts':dict(sorted(Counter(sum(p.values()) for p in origins.values()).items())),'origin_provider_counts':dict(sorted(Counter(len(p) for p in origins.values()).items()))}
    print(json.dumps({'event':'country_aggregated','country':country}),flush=True)
  summary={'scope':'Releasedmagnitude<=10000historicalhostingcohort; not exacttop10kpaperreproduction','primary':primary(results,countries),'countries':results,'coverage':cover,'multiplicity':totals,'conditional_provider_exposure':exposure,'origin_evidence_rows':rows,'source_sha256':receipt['sha256']}
  for arm in ('record','incidence','fractional'):
   order=sorted((c for c in countries if results[c]),key=lambda c:(-round(results[c][arm]['hhi'],12),c))
   summary.setdefault('ranks',{})[arm]={c:i+1 for i,c in enumerate(order)}
  if summary['primary']['state']=='complete':
   from statistics import median
   changes=[results[c]['fractional']['hhi']-results[c]['record']['hhi'] for c in countries]
   summary['primary'].update(median_absolute=median(abs(x) for x in changes),signed_range=[min(changes),max(changes)])
  metadata={}
  for provider,name,hq in db.execute('SELECT provider,name,hq FROM metadata ORDER BY provider,name,hq'):metadata.setdefault(provider,[]).append({'name':name,'hq_as_released':hq})
  (out/'results.json').write_text(json.dumps(summary,indent=2)+'\n');(out/'provider-metadata.json').write_text(json.dumps(metadata,indent=2)+'\n')
  (out/'terminal.json').write_text(json.dumps({'state':'full_transfer_and_aggregation_terminal','countries_registered':150,'countries_with_eligible_origins':sum(bool(v) for v in results.values()),'primary_state':summary['primary']['state'],'finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'files':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in ['source-receipt.json','results.json','provider-metadata.json','origin-evidence.jsonl.gz']}},indent=2)+'\n')
 finally:db.close()

if __name__=='__main__':
 out=Path(sys.argv[1])
 try:run(out)
 except Exception:
  if out.exists():
   p=out/'FIRST_FAILURE.txt'
   if not p.exists():p.write_text(traceback.format_exc())
  raise
