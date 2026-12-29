"""Import exercise hints as one PostgreSQL transaction."""
import argparse
import csv
import json
import os
from pathlib import Path

import psycopg

DEFAULT_DSN = "host=127.0.0.1 port=55423 dbname=trainer user=postgres password=local_admin"
HEADER = ["exercise_id", "hint"]


def import_hints(source, dsn):
    report = {"read": 0, "inserted": 0, "errors": [], "status": "rolled_back"}
    with psycopg.connect(dsn) as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS exercise_hints (
            exercise_id integer PRIMARY KEY REFERENCES exercise_catalog(id),
            hint varchar(300) NOT NULL CHECK(length(btrim(hint))>0))""")
        conn.execute("LOCK TABLE exercise_hints IN SHARE ROW EXCLUSIVE MODE")
        catalog = {row[0] for row in conn.execute("SELECT id FROM exercise_catalog")}
        seen = {row[0] for row in conn.execute("SELECT exercise_id FROM exercise_hints")}
        accepted = []
        with source.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            try:
                if next(reader, None) != HEADER:
                    report["errors"].append({"line": 1, "reason": "ожидался заголовок exercise_id,hint"})
                else:
                    for row in reader:
                        report["read"] += 1
                        try:
                            if len(row) != 2:
                                raise ValueError("ожидались два поля")
                            exercise_id, hint = int(row[0]), row[1].strip()
                            if exercise_id not in catalog:
                                raise ValueError("упражнение отсутствует в каталоге")
                            if exercise_id in seen:
                                raise ValueError("подсказка для упражнения уже есть")
                            if not hint or len(hint) > 300 or "\x00" in hint:
                                raise ValueError("недопустимый текст подсказки")
                            seen.add(exercise_id)
                            accepted.append((exercise_id, hint))
                        except ValueError as exc:
                            report["errors"].append({"line": reader.line_num, "reason": str(exc)})
            except (csv.Error, UnicodeError) as exc:
                report["errors"].append({"line": reader.line_num + 1, "reason": str(exc)})
        if not report["read"] and not report["errors"]:
            report["errors"].append({"line": 1, "reason": "нет строк данных"})
        if report["errors"]:
            conn.rollback()
            return report
        with conn.cursor() as cur:
            cur.executemany("INSERT INTO exercise_hints VALUES (%s, %s)", accepted)
        conn.commit()
        report.update(status="committed", inserted=len(accepted))
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    result = import_hints(args.source, os.getenv("TRAINER_ADMIN_DSN", DEFAULT_DSN))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["status"] == "committed" else 2)
