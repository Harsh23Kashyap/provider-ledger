"""Bind every country/provider projection to immutable complete aggregates."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent
read=lambda n:json.loads((R/n).read_text())
for n,h in read('SCIENCE_SEALS.json')['files'].items():assert hashlib.sha256((R/n).read_bytes()).hexdigest()==h,n
e=read('site/evidence.json');d=read('qa/first-cloud/results.json');m=read('qa/first-cloud/provider-metadata.json');assert e['primary']==d['primary'];assert e['source_receipt']==read('qa/first-cloud/source-receipt.json');assert len(e['countries'])==150;seen=set();providers=0
for c in e['countries']:
 code=c['country'];assert code not in seen;seen.add(code);p=R/'site'/c['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==c['sha256'];v=json.loads(p.read_text());assert v['country']==code and v['arms']==d['countries'][code];assert v['coverage']==c['coverage']==d['coverage'][code];assert v['multiplicity']==d['multiplicity'][code];assert v['exposure']==d['conditional_provider_exposure'][code];assert v['ranks']==c['ranks']=={a:r[code] for a,r in d['ranks'].items()};assert c['hhi']=={a:b['hhi'] for a,b in v['arms'].items()};assert c['mass']=={a:b['mass'] for a,b in v['arms'].items()};assert c['multihomed']==v['multiplicity']['multihomed_origins'];assert v['provider_metadata']=={p:m.get(p,[]) for p in v['arms']['record']['providers']};providers+=len(v['arms']['record']['providers'])
assert seen==set(d['countries']) and providers==87882
assert json.loads((R/'site/integrity.js').read_text().removeprefix('export const evidenceHash=').strip().removesuffix(';'))==hashlib.sha256((R/'site/evidence.json').read_bytes()).hexdigest()
print(json.dumps({'passed':True,'science_seals':25,'countries':150,'country_provider_entries':providers,'all_three_arms_metadata_exposure_coverage_bound':True}))
