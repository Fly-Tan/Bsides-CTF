rows = conn.execute(
    f"SELECT * FROM {table} {clause} ORDER BY {sort} ASC", params
).fetchall()
cfg = conn.execute("SELECT exposecols FROM apimeta WHERE tablename=?", (table,)).fetchone()
if cfg:
    expose = set(cfg["exposecols"].split(","))
    return [{k: v for k, v in dict(r).items() if k in expose} for r in rows]
