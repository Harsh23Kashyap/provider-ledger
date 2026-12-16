"""Hand-derived rational checks; no released measurement outcomes."""
from fractions import Fraction as F
from pathlib import Path
import json
from accounting import summarize,primary

def near(actual,expected):assert abs(actual-float(expected))<1e-14,(actual,expected)
r=summarize({'a':{'P':9},'b':{'Q':1}})
near(r['record']['hhi'],F(82,100));near(r['incidence']['hhi'],F(1,2));near(r['fractional']['hhi'],F(1,2))
r=summarize({'a':{'P':1,'Q':1},'b':{'P':1}})
near(r['record']['hhi'],F(5,9));near(r['fractional']['hhi'],F(5,8));near(r['fractional']['mass'],2)
edge=summarize({'only':{'P':1,'Q':1}});near(edge['fractional']['hhi'],F(1,2));assert edge['fractional']['finite_count_score'] is None
assert primary({'NA':r},['NA','US'])['state']=='incomplete'
assert primary({'NA':r},['NA'])['state']=='complete'
assert summarize({}) is None
out={'passed':True,'scope':'Authored arithmetic fixtures only; parser/resource/full-data gates pending','checks':['Repeated observations change record HHI but not distinct/fractional units','Multihomed fractional allocation checked against5/8','No invalid finite-count fractional EMD claim','NamibiaNA retained as country identity','Missing target country leaves primary incomplete'],'released_data_aggregated':False}
p=Path('qa/accounting-fixtures.json');p.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
