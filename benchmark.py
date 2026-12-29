import csv,time,statistics,sqlite3
from pathlib import Path
from core import TASKS,grade
with sqlite3.connect(':memory:') as db:
    db.executescript(Path('schema.sql').read_text(encoding='utf8'))
    def execute(q):
        c=db.execute(q);return c.fetchall(),len(c.description)
    with open('benchmark_results.csv','w',newline='') as f:
        out=csv.writer(f);out.writerow(['task','median_ms','stdev_ms','min_ms','max_ms'])
        for i,t in enumerate(TASKS,1):
            times=[]
            for _ in range(40):
                start=time.perf_counter()
                for _ in range(100):assert grade(t,t.sql,execute)[0]
                times.append((time.perf_counter()-start)*10)
            out.writerow([i,statistics.median(times),statistics.stdev(times),min(times),max(times)])
