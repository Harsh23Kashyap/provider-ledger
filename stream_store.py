"""Stream CSV observations into a bounded SQLite store; no cohort sampling."""
from collections import Counter
from pathlib import Path
import csv,hashlib,io,json,re,shutil,sqlite3,time

class CheckedStream(io.RawIOBase):
    def __init__(self,source,workdir,max_seconds=18000,min_free=2*1024**3,max_bytes=8211180688):
        self.source=source;self.workdir=Path(workdir);self.start=time.monotonic();self.max_seconds=max_seconds;self.min_free=min_free;self.max_bytes=max_bytes;self.bytes=0;self.md5=hashlib.md5();self.sha256=hashlib.sha256();self.last_disk_check=0
    def readable(self):return True
    def readinto(self,buffer):
        if time.monotonic()-self.start>self.max_seconds:raise RuntimeError('Frozen transfer/parser time budget exceeded')
        block=self.source.read(len(buffer))
        if not block:return 0
        self.bytes+=len(block)
        if self.bytes>self.max_bytes:raise RuntimeError('Source exceeds frozen byte count')
        self.md5.update(block);self.sha256.update(block);buffer[:len(block)]=block
        if self.bytes-self.last_disk_check>=64*1024**2:
            if shutil.disk_usage(self.workdir).free<self.min_free:raise RuntimeError('Free disk fell below frozen reserve')
            self.last_disk_check=self.bytes
        return len(block)

def initialize(path):
    if Path(path).exists():raise FileExistsError('Preserve first store; do not overwrite')
    db=sqlite3.connect(path)
    db.executescript('''PRAGMA journal_mode=DELETE; PRAGMA synchronous=FULL;
    CREATE TABLE origins(country TEXT,origin TEXT,n INTEGER NOT NULL,missing INTEGER NOT NULL,PRIMARY KEY(country,origin)) WITHOUT ROWID;
    CREATE TABLE observations(country TEXT,origin TEXT,provider TEXT,n INTEGER NOT NULL,PRIMARY KEY(country,origin,provider)) WITHOUT ROWID;
    CREATE TABLE metadata(provider TEXT,name TEXT,hq TEXT,PRIMARY KEY(provider,name,hq)) WITHOUT ROWID;''')
    return db

def ingest(text,db,countries,expected_header,max_store_bytes=4*1024**3):
    csv.field_size_limit(1024**2);reader=csv.DictReader(text)
    if reader.fieldnames!=expected_header:raise ValueError('Released CSV schema differs from frozen header')
    counts=Counter();country_counts={c:Counter() for c in countries}
    for row in reader:
        counts['all_rows']+=1
        if counts['all_rows']%5000==0:
            db.commit()
            path=Path(db.execute('PRAGMA database_list').fetchone()[2])
            if path.stat().st_size>max_store_bytes:raise RuntimeError('Frozen SQLite storage budget exceeded')
        if None in row or any(v is None for v in row.values()):raise ValueError('Malformed CSV column count')
        c=row['crux_country']
        if c not in countries:counts['outside_target_country_rows']+=1;continue
        rank=row['crux_rank_magn']
        if not re.fullmatch(r'[0-9]+',rank) or int(rank)<1:
            counts['invalid_rank_rows']+=1;country_counts[c]['invalid_rank_rows']+=1;continue
        if int(rank)>10000:counts['above_rank_threshold_rows']+=1;continue
        counts['selected_rows']+=1;country_counts[c]['selected_rows']+=1
        origin=row['crux_origin'];provider=row['org_id']
        if origin=='':counts['empty_origin_rows']+=1;country_counts[c]['empty_origin_rows']+=1;continue
        missing=provider==''
        db.execute('INSERT INTO origins VALUES(?,?,1,?) ON CONFLICT(country,origin) DO UPDATE SET n=n+1,missing=MAX(missing,excluded.missing)',(c,origin,int(missing)))
        if missing:counts['empty_provider_rows']+=1;country_counts[c]['empty_provider_rows']+=1
        else:
            db.execute('INSERT INTO observations VALUES(?,?,?,1) ON CONFLICT(country,origin,provider) DO UPDATE SET n=n+1',(c,origin,provider))
            db.execute('INSERT OR IGNORE INTO metadata VALUES(?,?,?)',(provider,row['org_name'],row['org_country']))
    db.commit()
    return {'global':dict(counts),'countries':{c:dict(v) for c,v in sorted(country_counts.items())}}

def country_origins(db,country):
    result={}
    for origin,provider,n in db.execute('''SELECT o.origin,o.provider,o.n FROM observations o JOIN origins i ON i.country=o.country AND i.origin=o.origin WHERE o.country=? AND i.missing=0 ORDER BY o.origin,o.provider''',(country,)):
        result.setdefault(origin,{})[provider]=n
    return result

def coverage(db,country):
    total,rows,bad,badrows=db.execute('SELECT COUNT(*),COALESCE(SUM(n),0),COALESCE(SUM(missing),0),COALESCE(SUM(CASE WHEN missing=1 THEN n ELSE 0 END),0) FROM origins WHERE country=?',(country,)).fetchone()
    return {'selected_nonempty_origins':total,'selected_nonempty_origin_rows':rows,'excluded_origins_any_missing_provider':bad,'excluded_origin_rows':badrows,'eligible_origins':total-bad,'eligible_record_rows':rows-badrows}
