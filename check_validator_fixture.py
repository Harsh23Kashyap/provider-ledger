"""Exercise the separate terminal verifier in an isolated authored workspace."""
from pathlib import Path
import gzip,hashlib,json,shutil,subprocess,sys,tempfile
R=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as name:
 root=Path(name);out=root/'out';out.mkdir();shutil.copy2(R/'validate_results.py',root/'validate_results.py');inventory=json.loads((R/'source-country-inventory.json').read_text());(root/'source-country-inventory.json').write_text(json.dumps(inventory));countries=[x['country'] for x in inventory['countries']]
 (root/'STUDY_INPUTS.json').write_text(json.dumps({'bytes':7,'md5':'authored-fixture-only'}));(out/'source-receipt.json').write_text(json.dumps({'full_file_verified':True,'bytes':7,'md5':'authored-fixture-only'}))
 results={'countries':{},'coverage':{},'conditional_provider_exposure':{},'origin_evidence_rows':150,'primary':{'state':'complete','mean_absolute_hhi_difference':0}}
 with gzip.open(out/'origin-evidence.jsonl.gz','wt') as f:
  for c in countries:
   f.write(json.dumps({'country':c,'origin_sha256':hashlib.sha256(c.encode()).hexdigest(),'providers':{'P':1}})+'\n')
   results['countries'][c]={arm:{'mass':1,'hhi':1,'finite_count_score':None if arm=='fractional' else 0,'providers':{'P':1}} for arm in ['record','incidence','fractional']};results['coverage'][c]={'eligible_origins':1};results['conditional_provider_exposure'][c]={'providers':{'P':{'any_observed_provider_origins':1,'sole_observed_provider_origins':1}}}
 (out/'results.json').write_text(json.dumps(results));terminal={'files':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in ['source-receipt.json','origin-evidence.jsonl.gz','results.json']}};(out/'terminal.json').write_text(json.dumps(terminal))
 good=subprocess.run([sys.executable,str(root/'validate_results.py'),str(out)],capture_output=True,text=True);assert good.returncode==0,good.stderr
 # Deliberately change one aggregate and reseal its fixture receipt: arithmetic,
 # rather than only the terminal hash gate, must reject the inconsistency.
 results['countries'][countries[0]]['fractional']['hhi']=.9;(out/'results.json').write_text(json.dumps(results));terminal['files']['results.json']=hashlib.sha256((out/'results.json').read_bytes()).hexdigest();(out/'terminal.json').write_text(json.dumps(terminal))
 bad=subprocess.run([sys.executable,str(root/'validate_results.py'),str(out)],capture_output=True,text=True);assert bad.returncode!=0
 receipt={'passed':True,'authored_countries':150,'valid_terminal_accepted':True,'numerically_changed_but_rehashed_result_rejected':True,'real_measurement_outcomes_read':False,'independent_validator_stdout':good.stdout.strip()}
Path('qa/validator-fixture.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
