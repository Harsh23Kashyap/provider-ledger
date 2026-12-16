"""Independently reaggregate preserved per-origin evidence using Decimal."""
from pathlib import Path
from decimal import Decimal,localcontext
from collections import Counter,defaultdict
import gzip,hashlib,json,sys
R=Path(__file__).resolve().parent;out=Path(sys.argv[1]);terminal=json.loads((out/'terminal.json').read_text())
for name,digest in terminal['files'].items():assert hashlib.sha256((out/name).read_bytes()).hexdigest()==digest,name
results=json.loads((out/'results.json').read_text());source=json.loads((out/'source-receipt.json').read_text());inputs=json.loads((R/'STUDY_INPUTS.json').read_text())
assert set(results['countries'])=={x['country'] for x in json.loads((R/'source-country-inventory.json').read_text())['countries']}
assert source['full_file_verified'] and source['bytes']==inputs['bytes'] and source['md5']==inputs['md5']
with localcontext() as context:
 context.prec=50
 masses=defaultdict(lambda:{'record':Counter(),'incidence':Counter(),'fractional':defaultdict(Decimal)})
 counts=Counter();seen=defaultdict(set);any_count=defaultdict(Counter);sole=defaultdict(Counter)
 with gzip.open(out/'origin-evidence.jsonl.gz','rt') as handle:
  for line in handle:
   row=json.loads(line);c=row['country'];assert row['origin_sha256'] not in seen[c];seen[c].add(row['origin_sha256']);p=row['providers'];assert p and all(k and isinstance(n,int) and n>0 for k,n in p.items());counts[c]+=1
   for provider,n in p.items():
    masses[c]['record'][provider]+=n;masses[c]['incidence'][provider]+=1;masses[c]['fractional'][provider]+=Decimal(1)/len(p);any_count[c][provider]+=1
   if len(p)==1:sole[c][next(iter(p))]+=1
 differences=[];missing=[]
 for country,saved in results['countries'].items():
  if not saved:assert counts[country]==0;missing.append(country);continue
  assert counts[country]==results['coverage'][country]['eligible_origins']
  derived={}
  for arm in ('record','incidence','fractional'):
   values=masses[country][arm];total=sum(Decimal(v) for v in values.values());hhi=sum((Decimal(v)/total)**2 for v in values.values());derived[arm]=hhi
   assert abs(float(total)-saved[arm]['mass'])<1e-8
   assert abs(float(hhi)-saved[arm]['hhi'])<1e-12
   assert set(values)==set(saved[arm]['providers'])
   for provider,v in values.items():assert abs(float(v)-saved[arm]['providers'][provider])<1e-8
   if arm=='fractional':assert saved[arm]['finite_count_score'] is None
   else:assert abs(float(hhi-1/total)-saved[arm]['finite_count_score'])<1e-12
  for p,v in results['conditional_provider_exposure'][country]['providers'].items():assert v=={'any_observed_provider_origins':any_count[country][p],'sole_observed_provider_origins':sole[country][p]}
  differences.append(derived['fractional']-derived['record'])
 assert sum(counts.values())==results['origin_evidence_rows']
 if missing:assert results['primary']['state']=='incomplete' and set(missing)==set(results['primary']['missing_countries'])
 else:
  assert len(differences)==150 and results['primary']['state']=='complete'
  mean=sum(abs(x) for x in differences)/150;assert abs(float(mean)-results['primary']['mean_absolute_hhi_difference'])<1e-12
receipt={'passed':True,'source_full_hash_verified':True,'independent_decimal_country_aggregates':len(masses),'origin_records_checked':sum(counts.values()),'missing_target_countries':missing,'training_or_network_performed':False,'scope':'Independent aggregation from the same saved eligible-origin projection; not an independent source measurement or ingestion.'}
p=out/'independent-validation.json';assert not p.exists();p.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
