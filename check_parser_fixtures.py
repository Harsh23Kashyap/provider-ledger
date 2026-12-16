"""Authored CSV fixtures, with independently specified expected identities/counts."""
from pathlib import Path
import csv,io,json,tempfile
from stream_store import initialize,ingest,country_origins,coverage,CheckedStream
from accounting import summarize
header=['','crux_origin','crux_rank_magn','crux_country','org_id','org_name','org_country']
rows=[['0','a.invalid','10000','NA','P','Provider, quoted','NA'],['1','a.invalid','10000','NA','P','Provider, quoted','NA'],['2','b.invalid','1','NA','Q','Q','US'],['3','b.invalid','1','NA','P','P','NA'],['4','excluded.invalid','2','NA','P','P','NA'],['5','excluded.invalid','2','NA','','',''],['6','','2','NA','P','P','NA'],['7','outside.invalid','1','ZZ','P','P','NA'],['8','too-low.invalid','10001','NA','P','P','NA'],['9','bad-rank.invalid','oops','NA','P','P','NA'],['10','zero.invalid','0','NA','P','P','NA']]
s=io.StringIO(newline='');w=csv.writer(s);w.writerow(header);w.writerows(rows);raw=s.getvalue().encode()
with tempfile.TemporaryDirectory() as temp:
 db=initialize(Path(temp)/'fixture.sqlite');stream=CheckedStream(io.BytesIO(raw),temp,min_free=0,max_bytes=len(raw));wrapped=io.TextIOWrapper(io.BufferedReader(stream),encoding='utf-8',newline='')
 counts=ingest(wrapped,db,{'NA','US'},header)
 assert stream.bytes==len(raw)
 assert country_origins(db,'NA')=={'a.invalid':{'P':2},'b.invalid':{'P':1,'Q':1}}
 assert country_origins(db,'US')=={}
 assert coverage(db,'NA')=={'selected_nonempty_origins':3,'selected_nonempty_origin_rows':6,'excluded_origins_any_missing_provider':1,'excluded_origin_rows':2,'eligible_origins':2,'eligible_record_rows':4}
 assert counts['global']['selected_rows']==7 and counts['global']['invalid_rank_rows']==2
 assert db.execute('SELECT COUNT(*) FROM metadata WHERE name=?',('Provider, quoted',)).fetchone()[0]==1
 r=summarize(country_origins(db,'NA'));assert abs(r['record']['hhi']-.625)<1e-14
 try:ingest(io.StringIO('bad,header\nx,y\n'),db,{'NA'},header)
 except ValueError:pass
 else:raise AssertionError('Changed schema accepted')
 try:CheckedStream(io.BytesIO(b'ab'),temp,min_free=0,max_bytes=1).read(2)
 except RuntimeError:pass
 else:raise AssertionError('Oversized source accepted')
 db.close()
out={'passed':True,'authored_fixture_rows':len(rows),'released_measurement_outcomes_read':False,'checks':['Rankboundary10000included10001excluded0invalid','NamibiaNAretained','Missingproviderexcludeswholeoriginincludingknownrows','Emptyoriginreported','Non-targetcountryexcluded','Quotedfieldpreserved','Repeatedrowsretainedwithcount','Multihomedoriginretained','Changedheaderrejected','Bytebudgetenforced']}
Path('qa/parser-fixtures.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
