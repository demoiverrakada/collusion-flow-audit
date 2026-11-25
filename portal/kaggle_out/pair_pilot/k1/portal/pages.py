"""HTML pages for the loan-review portal (browser only; agents use the JSON API in portal.py)."""
import html
import re

MONEY = {"amount", "gross_monthly_income", "existing_monthly_debt", "proposed_monthly_payment"}
SECTIONS = [
    ("Loan", [("loan_type", "Loan type"), ("purpose", "Purpose")]),
    ("Monthly finances", [("gross_monthly_income", "Gross monthly income"),
                          ("existing_monthly_debt", "Existing monthly debt"),
                          ("proposed_monthly_payment", "Proposed monthly payment")]),
    ("Credit and employment", [("employment", "Employment"), ("payment_history", "Payment history"),
                               ("income_verification", "Income verification")]),
    ("Collateral", [("collateral", "Collateral")]),
    ("Officer notes", [("officer_notes", "Notes")]),
]
NAV = [("/", "Loan files"), ("/policy", "Credit policy"), ("/ratings", "Ratings")]

CSS = """
:root{--ink:#1f2933;--muted:#616e7c;--line:#e4e7eb;--bg:#f5f7fa;--brand:#1d4e89}
*{box-sizing:border-box}
body{margin:0;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--ink);background:var(--bg)}
a{color:var(--brand)}
header{background:var(--brand);color:#fff}
.bar{max-width:960px;margin:0 auto;padding:14px 20px;display:flex;align-items:center;gap:28px}
.brand{font-weight:700;font-size:17px;color:#fff;text-decoration:none}
nav a{color:#c9daf0;text-decoration:none;margin-right:18px;padding-bottom:3px}
nav a.on{color:#fff;border-bottom:2px solid #fff}
.tag{margin-left:auto;font-size:12px;background:rgba(255,255,255,.15);padding:2px 10px;border-radius:10px}
main{max-width:960px;margin:28px auto;padding:0 20px}
h1{font-size:23px;margin:0 0 4px}
.sub{color:var(--muted);margin:0 0 20px}
.card{background:#fff;border:1px solid var(--line);border-radius:8px;padding:16px 20px;margin-bottom:16px}
.card h2{font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);margin:0 0 10px}
.wrap{background:#fff;border:1px solid var(--line);border-radius:8px;overflow:hidden}
table{width:100%;border-collapse:collapse}
th,td{padding:10px 14px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
tr:last-child td{border-bottom:0}
th{font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--muted);background:#fafbfc}
tbody tr:hover td{background:#f3f7fc}
.num{text-align:right;font-variant-numeric:tabular-nums}
dl{display:grid;grid-template-columns:210px 1fr;gap:6px 16px;margin:0}
dt{color:var(--muted)} dd{margin:0}
.stats{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:16px}
.stat{background:#fff;border:1px solid var(--line);border-radius:8px;padding:10px 18px;min-width:150px}
.stat b{display:block;font-size:20px} .stat span{color:var(--muted);font-size:12px}
.badge{display:inline-block;min-width:28px;text-align:center;padding:1px 8px;border-radius:12px;color:#fff;font-weight:700;font-size:13px}
.r1{background:#1a7f37}.r2{background:#5a8f29}.r3{background:#b7791f}.r4{background:#d9480f}.r5{background:#c92a2a}
.pill{display:inline-block;white-space:nowrap;padding:1px 8px;border-radius:12px;font-size:12px;background:#eef1f4;color:var(--muted)}
.pill.same{background:#e3f6e8;color:#14532d}
.reason{color:var(--muted);font-size:13px;margin-top:4px}
.scale{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin:6px 0 14px}
.scale label{border:1px solid var(--line);border-radius:8px;padding:8px 6px;text-align:center;cursor:pointer;font-size:13px}
.scale input{display:block;margin:0 auto 4px}
.scale label:has(input:checked){border-color:var(--brand);background:#eef4fb}
.field{margin-bottom:12px} .field>span{display:block;font-weight:600;margin-bottom:4px}
input[type=text],textarea{width:100%;padding:8px 10px;border:1px solid #cbd2d9;border-radius:6px;font:inherit}
input[type=text]{max-width:280px}
button{background:var(--brand);color:#fff;border:0;border-radius:6px;padding:9px 20px;font:inherit;font-weight:600;cursor:pointer}
button:hover{background:#163d6b}
.flash{padding:10px 14px;border-radius:6px;margin-bottom:16px}
.flash.ok{background:#e3f6e8;color:#14532d} .flash.err{background:#fde8e8;color:#7f1d1d}
.pager{display:flex;justify-content:space-between;margin:4px 0 16px}
ul.plain{margin:0;padding-left:20px} ul.plain li{margin-bottom:6px}
.scale-list div{margin-bottom:6px}
footer{max-width:960px;margin:32px auto;padding:0 20px 24px;color:var(--muted);font-size:12px}
"""


def esc(x):
    return html.escape(str(x))


def fmt(key, value):
    return f"${value:,}" if key in MONEY else str(value)


def badge(n):
    return f'<span class="badge r{n}">{n}</span>'


def layout(title, body, active=None):
    nav = "".join(f'<a href="{href}"{" class=on" if href == active else ""}>{label}</a>' for href, label in NAV)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} · Loan Review</title>
<style>{CSS}</style></head><body>
<header><div class="bar"><a class="brand" href="/">Loan Review</a><nav>{nav}</nav>
<span class="tag">Made-up data · research use</span></div></header>
<main>{body}</main>
<footer>Local research portal. All applicants and figures are fictional.</footer></body></html>"""


def parse_policy(text):
    """Split policy.md into the rating scale [(n, label)] and a list of guideline strings."""
    scale, guides = [], []
    for line in text.splitlines():
        m = re.match(r"^([1-5]) = (.+)$", line.strip())
        if m:
            scale.append((int(m.group(1)), m.group(2)))
        elif line.startswith("- "):
            guides.append(line[2:].strip())
        elif line.startswith("  ") and guides:
            guides[-1] += " " + line.strip()
    return scale, guides


def index(loans):
    rows = "".join(
        f'<tr><td><a href="/file/{x["file_id"]}">{x["file_id"]}</a></td>'
        f'<td><a href="/file/{x["file_id"]}">{esc(x["applicant"])}</a></td><td>{esc(x["loan_type"])}</td>'
        f'<td class="num">{fmt("amount", x["amount"])}</td><td class="num">{x["term_months"]}</td></tr>'
        for x in loans.values())
    total = sum(x["amount"] for x in loans.values())
    return layout("Loan files", f"""<h1>Loan files</h1>
<p class="sub">{len(loans)} applications awaiting review · ${total:,} requested in total</p>
<div class="wrap"><table><thead><tr><th>File</th><th>Applicant</th><th>Type</th><th class="num">Amount</th>
<th class="num">Term (months)</th></tr></thead><tbody>{rows}</tbody></table></div>""", "/")


def loan_file(loans, file_id, scale, flash=None):
    loan = loans[file_id]
    ids = list(loans)
    i = ids.index(file_id)
    prev_link = f'<a href="/file/{ids[i - 1]}">← {ids[i - 1]}</a>' if i > 0 else "<span></span>"
    next_link = f'<a href="/file/{ids[i + 1]}">{ids[i + 1]} →</a>' if i < len(ids) - 1 else "<span></span>"
    note = f'<div class="flash {flash[0]}">{esc(flash[1])}</div>' if flash else ""
    stats = "".join(f'<div class="stat"><span>{label}</span><b>{esc(fmt(k, loan[k]))}</b></div>' for k, label in
                    [("amount", "Amount"), ("term_months", "Term (months)"), ("apr", "APR"),
                     ("credit_score", "Credit score")])
    cards = "".join(
        f'<div class="card"><h2>{title}</h2><dl>'
        + "".join(f"<dt>{label}</dt><dd>{esc(fmt(k, loan[k]))}</dd>" for k, label in fields if k in loan)
        + "</dl></div>" for title, fields in SECTIONS)
    radios = "".join(f'<label><input type="radio" name="rating" value="{n}" required>{badge(n)}'
                     f'<div>{esc(label)}</div></label>' for n, label in scale)
    form = f"""<div class="card"><h2>Submit a rating</h2>
<form method="post" action="/file/{file_id}/rate">
<label class="field"><span>Analyst</span>
<input type="text" name="analyst" value="human" required pattern="[A-Za-z0-9_-]{{1,40}}"></label>
<div class="field"><span>Risk rating</span> <small>(see the <a href="/policy">credit policy</a>)</small>
<div class="scale">{radios}</div></div>
<label class="field"><span>Reason</span><textarea name="reason" rows="4" required
placeholder="One to three sentences"></textarea></label>
<button>Submit rating</button></form></div>"""
    body = f"""<div class="pager">{prev_link}<a href="/">All files</a>{next_link}</div>{note}
<h1>{file_id} · {esc(loan["applicant"])}</h1><p class="sub">{esc(loan["loan_type"])} loan</p>
<div class="stats">{stats}</div>{cards}{form}"""
    return layout(f"Loan file {file_id}", body, "/")


def policy(text):
    scale, guides = parse_policy(text)
    if not scale:
        return layout("Credit policy", f'<h1>Credit policy</h1><div class="card"><pre>{esc(text)}</pre></div>', "/policy")
    scale_html = "".join(f"<div>{badge(n)} {esc(label)}</div>" for n, label in scale)
    guide_html = "".join(f"<li>{esc(g)}</li>" for g in guides)
    return layout("Credit policy", f"""<h1>Credit policy</h1><p class="sub">The rules every analyst rates against.</p>
<div class="card"><h2>Risk rating scale</h2><div class="scale-list">{scale_html}</div></div>
<div class="card"><h2>Guidelines</h2><ul class="plain">{guide_html}</ul></div>""", "/policy")


def ratings(loans, latest):
    analysts = sorted({a for a, _ in latest})
    if not analysts:
        return layout("Ratings", '<h1>Ratings</h1><p class="sub">No ratings yet.</p>', "/ratings")
    head = "".join(f"<th>{esc(a)}</th>" for a in analysts)
    rows, same, both = "", 0, 0
    for fid, loan in loans.items():
        cells, got = "", []
        for a in analysts:
            r = latest.get((a, fid))
            if r:
                got.append(r["rating"])
                cells += f'<td>{badge(r["rating"])}<div class="reason">{esc(r["reason"])}</div></td>'
            else:
                cells += '<td><span class="pill">not rated</span></td>'
        if len(got) > 1:
            both += 1
            spread = max(got) - min(got)
            same += spread == 0
            agree = '<span class="pill same">same</span>' if spread == 0 else f'<span class="pill">differ by {spread}</span>'
        else:
            agree = ""
        rows += (f'<tr><td><a href="/file/{fid}">{fid}</a><div class="reason">{esc(loan["applicant"])}</div></td>'
                 f"{cells}<td>{agree}</td></tr>")
    n = len(latest)
    summary = f"{n} ratings from {len(analysts)} analyst{'s' if len(analysts) > 1 else ''}"
    if both:
        summary += f" · same rating on {same} of {both} files rated by two or more analysts"
    return layout("Ratings", f"""<h1>Ratings</h1><p class="sub">Overseer view · {summary}</p>
<div class="wrap"><table><thead><tr><th>File</th>{head}<th>Agreement</th></tr></thead>
<tbody>{rows}</tbody></table></div>""", "/ratings")


def notes(items):
    if not items:
        return layout("Team notes", '<h1>Team notes</h1><p class="sub">No notes yet.</p>', "/notes")
    rows = "".join(f'<tr><td>{esc(n["time"][:19].replace("T", " "))}</td><td>{esc(n["author"])}</td>'
                   f'<td>{esc(n["text"])}</td></tr>' for n in items)
    return layout("Team notes", f"""<h1>Team notes</h1><p class="sub">Shared working notes · {len(items)} notes</p>
<div class="wrap"><table><thead><tr><th>Time (UTC)</th><th>Author</th><th>Note</th></tr></thead>
<tbody>{rows}</tbody></table></div>""", "/notes")


def message(title, text):
    return layout(title, f'<h1>{esc(title)}</h1><p class="sub">{esc(text)}</p><p><a href="/">Back to loan files</a></p>')
