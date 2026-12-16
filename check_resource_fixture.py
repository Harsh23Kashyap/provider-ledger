"""Bounded authored-row resource smoke, not a measurement dataset."""
from pathlib import Path
import csv,io,json,time,tempfile,shutil
from stream_store import initialize,ingest,country_origins
from accounting import summarize
header=['','crux_origin','crux_rank_magn','crux_country','org_id','org_name','org_country']
with tempfile.TemporaryDirectory() as temp:
 start=time.monotonic();path=Path(temp)/'fixture.csv'
 with path.open('w',newline='') as f:
  w=csv.writer(f);w.writerow(header)
  for i in range(100000):w.writerow([i,f'origin-{i//4}.invalid','10000','NA',f'P{i%7}','Authored provider','NA'])
 db=initialize(Path(temp)/'fixture.sqlite')
 with path.open(newline='') as f:counts=ingest(f,db,{'NA'},header)
 origins=country_origins(db,'NA');assert len(origins)==25000 and counts['global']['selected_rows']==100000
 result=summarize(origins);assert result['fractional']['mass']==25000
 db.close();out={'passed':True,'authored_rows':100000,'authored_origins':25000,'elapsed_seconds':time.monotonic()-start,'sqlite_bytes':(Path(temp)/'fixture.sqlite').stat().st_size,'csv_bytes':path.stat().st_size,'scope':'This fixture does not prove full release resource fit. Fullrun enforces independent4GiBstore/2GiBreserve/18000s budgets.','real_measurements_aggregated':False}
Path('qa/resource-fixture.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
