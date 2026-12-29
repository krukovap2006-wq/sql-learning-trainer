"""Search Russian exercise descriptions and compare with substring matching."""
import argparse
import json
import statistics
import time

import psycopg

from app import DSN

FTS = """SELECT id, title, ts_rank(document, plainto_tsquery('russian', %s)) AS rank
FROM exercise_catalog WHERE document @@ plainto_tsquery('russian', %s)
ORDER BY rank DESC, id"""
SUBSTRING = """SELECT id, title FROM exercise_catalog
WHERE (title || ' ' || description) ILIKE %s ESCAPE '!' ORDER BY id"""


def find_exercises(term, dsn=DSN):
    with psycopg.connect(dsn) as conn:
        return conn.execute(FTS, (term, term)).fetchall()


def compare(term, dsn=DSN, repeats=40):
    with psycopg.connect(dsn) as conn:
        def measure(sql, params):
            samples = []
            rows = conn.execute(sql, params).fetchall()
            for _ in range(repeats):
                start = time.perf_counter_ns()
                conn.execute(sql, params).fetchall()
                samples.append((time.perf_counter_ns() - start) / 1e6)
            return {"ids": [row[0] for row in rows], "median_ms": statistics.median(samples),
                    "stdev_ms": statistics.stdev(samples)}
        literal = term.replace("!", "!!").replace("%", "!%").replace("_", "!_")
        return {"query": term, "repeats": repeats, "fts": measure(FTS, (term, term)),
                "substring": measure(SUBSTRING, (f"%{literal}%",))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("term")
    parser.add_argument("--compare", action="store_true")
    args = parser.parse_args()
    print(json.dumps(compare(args.term) if args.compare else find_exercises(args.term),
                     ensure_ascii=False, indent=2))
