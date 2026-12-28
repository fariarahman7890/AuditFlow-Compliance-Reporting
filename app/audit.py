import csv
import hashlib
import html
import json
import random
from collections import Counter
from datetime import date
from pathlib import Path

FIELDS=["record_id","date","account","amount_cents","currency","kyc_status","approval"]
def generate(path, rows=1000, seed=42):
    rng=random.Random(seed)
    with Path(path).open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader()
        for i in range(rows):
            w.writerow({"record_id":f"R{i:07d}","date":f"2026-12-{rng.randint(1,28):02d}","account":f"DEMO-{rng.randrange(100):03d}","amount_cents":-1 if i%71==0 else rng.randint(1,1500000),"currency":"USD" if i%61 else "BAD","kyc_status":"verified" if i%53 else "pending","approval":"approved" if i%47 else "pending"})
def classify(row):
    flags=[]
    if not row.get("account","").startswith("DEMO-"): flags.append("missing_or_invalid_account")
    try: date.fromisoformat(row.get("date",""))
    except ValueError: flags.append("invalid_date")
    try:
        cents=int(row["amount_cents"])
        if cents<=0: flags.append("nonpositive_amount")
        if cents>=1000000 and row.get("approval")!="approved": flags.append("large_amount_pending_approval")
    except (ValueError,TypeError,KeyError): flags.append("invalid_amount")
    if row.get("currency") not in {"USD","EUR","GBP"}: flags.append("unsupported_currency")
    if row.get("kyc_status")!="verified": flags.append("kyc_not_verified")
    return flags
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def run(source,output):
    root=Path(output);root.mkdir(parents=True,exist_ok=True)
    flags=Counter();seen=set();rows=0;flagged=0
    with Path(source).open(newline="") as f,(root/"exceptions.csv").open("w",newline="") as out:
        reader=csv.DictReader(f)
        if not reader.fieldnames or set(FIELDS)-set(reader.fieldnames): raise ValueError("missing required columns")
        w=csv.writer(out);w.writerow(["row_number","record_id","rule"])
        for row in reader:
            rows+=1; rules=classify(row); rid=row.get("record_id","")
            if not rid: rules.append("missing_id")
            elif rid in seen: rules.append("duplicate_id")
            seen.add(rid)
            if rules: flagged+=1
            for rule in rules: flags[rule]+=1;w.writerow([rows,rid,rule])
    report={"scope":"synthetic demonstration; not regulatory certification","input_sha256":sha(source),"records":rows,"passed":rows-flagged,"flagged":flagged,"rule_counts":dict(sorted(flags.items()))}
    (root/"summary.json").write_text(json.dumps(report,indent=2)+chr(10))
    items="".join(f"<tr><td>{html.escape(k)}</td><td>{v}</td></tr>" for k,v in report["rule_counts"].items())
    (root/"report.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>AuditFlow Report</title><style>body{{font:16px system-ui;color:#17233c;max-width:950px;margin:50px auto;padding:24px;background:#f4f6fb}}section{{background:white;border:1px solid #dfe4eb;padding:24px;border-radius:12px;margin:20px 0}}.metrics{{display:flex;gap:40px;flex-wrap:wrap}}strong{{display:block;font-size:30px}}table{{border-collapse:collapse;width:100%}}td,th{{text-align:left;padding:12px;border-bottom:1px solid #dde4ee}}code{{overflow-wrap:anywhere}}</style><h1>AuditFlow | Control report</h1><p>Synthetic records · illustrative checks only</p><section class="metrics"><div><strong>{rows}</strong>Records</div><div><strong>{report['passed']}</strong>Passed</div><div><strong>{flagged}</strong>Flagged</div></section><section><h2>Exceptions by rule</h2><table><tr><th>Rule</th><th>Count</th></tr>{items}</table></section><section><h2>Input integrity</h2><code>{report['input_sha256']}</code></section></html>""")
    manifest={p.name:sha(p) for p in (root/"exceptions.csv",root/"summary.json",root/"report.html")}
    (root/"manifest.json").write_text(json.dumps(manifest,indent=2)+chr(10))
    return report
