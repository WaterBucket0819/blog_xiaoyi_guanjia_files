import sqlite3, sys, os, glob

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

for db in glob.glob(r"recon\appdata\*.db"):
    print("=" * 70)
    print("DB:", db)
    try:
        con = sqlite3.connect("file:%s?mode=ro" % db.replace("\\", "/"), uri=True)
        tables = [r[0] for r in con.execute(
            "select name from sqlite_master where type='table'")]
        print("tables:", tables)
        for t in tables:
            if t.startswith("android_") or t == "sqlite_sequence":
                continue
            try:
                n = con.execute('select count(*) from "%s"' % t).fetchone()[0]
            except Exception as e:
                print("  [%s] count error: %s" % (t, e))
                continue
            cols = [d[1] for d in con.execute('pragma table_info("%s")' % t)]
            print("\n  -- %s  (%d rows)  cols=%s" % (t, n, cols))
            if n == 0:
                continue
            for row in con.execute('select * from "%s" limit 20' % t):
                cells = []
                for c, v in zip(cols, row):
                    s = repr(v)
                    if len(s) > 400:
                        s = s[:400] + "...<truncated %d>" % len(s)
                    cells.append("%s=%s" % (c, s))
                print("     " + " | ".join(cells))
    except Exception as e:
        print("  open failed:", e)

for x in glob.glob(r"recon\appdata\*.xml"):
    print("=" * 70)
    print("XML:", x)
    with open(x, "r", encoding="utf-8", errors="replace") as f:
        d = f.read()
    print(d[:4000])
