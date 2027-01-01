"""pages.py - builds every screen of the SubAudit website.

Order of screens:
  landing -> connect -> scanning -> usage -> reveal -> quick wins -> dashboard
The dashboard has five tabs: overview, subscriptions, calendar, insights, family.
"""
import calendar
from collections import Counter
from html import escape

from merchants import category_of

COLOURS = {"Video": "#ef4444", "Music": "#059669", "Cloud": "#3b82f6", "Other": "#8b5cf6"}
TABS = [("overview", "Overview"), ("subscriptions", "Subscriptions"),
        ("calendar", "Calendar"), ("insights", "Insights"), ("family", "Family")]
SHIELD = ("<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' "
          "stroke-linecap='round' stroke-linejoin='round' aria-hidden='true'>"
          "<path d='M12 3l8 3v6c0 5-3.5 8-8 9-4.500-1-8-4-8-9V6z'/><path d='M9 12l2 2 4-4'/></svg>")

CSS = """
*{box-sizing:border-box}body{margin:0;background:#0f172a;color:#0f172a;font:16px/1.5 system-ui,sans-serif}
.app{max-width:860px;min-height:100vh;margin:auto;background:#f8fafc;display:flex;flex-direction:column;
box-shadow:0 0 60px #0008}.app.dark{background:#020617;color:#f1f5f9}
.strip{background:#020617;color:#cbd5e1;padding:9px 20px;font-size:13px;display:flex;justify-content:space-between;
align-items:center;border-bottom:1px solid #1e293b}.strip form{margin:0}.strip button{background:#0f172a;color:#cbd5e1;
border:1px solid #334155;padding:4px 12px;font-size:13px}
.screen{padding:44px 48px;flex:1;display:flex;flex-direction:column;animation:in .45s both}
@keyframes in{from{opacity:0;transform:translateY(12px)}}.mid{text-align:center;align-items:center}
h1,h2,h3,p{margin:0}h1{font-size:46px;line-height:1.1;letter-spacing:-1px}h2{font-size:32px;line-height:1.25;letter-spacing:-.5px}
h3{font-size:18px}.green{color:#059669}.dark .green{color:#34d399}.soft{color:#64748b}.dark .soft{color:#94a3b8}
.tag{display:inline-block;font:700 13px ui-monospace,monospace;letter-spacing:1px;text-transform:uppercase;padding:5px 14px;
border-radius:20px;background:#d1fae5;color:#065f46}.dark .tag{background:#064e3b;color:#6ee7b7}
.shield{width:84px;height:84px;padding:20px;border-radius:22px;background:#ecfdf5;border:1px solid #a7f3d0;color:#059669}
.card{background:#fff;border:1px solid #e2e8f0;border-radius:20px;padding:22px 24px;box-shadow:0 1px 4px #0f172a12}
.dark .card{background:#0f172a;border-color:#1e293b;box-shadow:none}
.stack{display:flex;flex-direction:column;gap:14px}.two{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.three{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.between{display:flex;justify-content:space-between;gap:16px;align-items:center}
.mini{background:#f8fafc;border:1px solid #e9eef5;border-radius:14px;padding:12px 14px}
button,.btn{font:600 15px system-ui,sans-serif;border:1px solid #cbd5e1;background:#fff;color:#0f172a;border-radius:12px;
padding:9px 16px;cursor:pointer;text-decoration:none;display:inline-block}button:hover,.btn:hover{filter:brightness(.95)}
button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid #60a5fa;outline-offset:2px}
.go{background:#047857;border-color:#047857;color:#fff;font-size:19px;padding:17px 26px;border-radius:16px;width:100%;text-align:center}
.fix{background:#047857;border-color:#047857;color:#fff}.grow{flex:1}form{margin:0}.w{width:100%;max-width:620px}
.pick{display:block;cursor:pointer}.pick input{margin-right:10px;width:18px;height:18px;accent-color:#059669}
.pick:has(input:checked) .card{border-color:#10b981;box-shadow:0 0 0 2px #10b98155}
textarea{width:100%;font:14px ui-monospace,monospace;padding:12px;border:1px solid #334155;border-radius:12px;background:#020617;color:#e2e8f0}
.ring{width:100px;height:100px;border-radius:50%;border:4px solid #1e293b;border-top-color:#34d399;animation:spin 1.1s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}.log{font:14px/1.9 ui-monospace,monospace;color:#6ee7b7;text-align:left}
.log p{animation:in .4s both}.leak{color:#f87171}.huge{font-size:76px;font-weight:800;line-height:1.1;letter-spacing:-2px}
.logo{width:42px;height:42px;border-radius:12px;color:#fff;display:grid;place-items:center;font-weight:700;flex:none}
.who{display:flex;gap:14px;align-items:center}.pill{font-size:13px;font-weight:700;padding:3px 11px;border-radius:12px;background:#e0e7ff;color:#3730a3}
.pill.red{background:#fee2e2;color:#991b1b}.pill.ok{background:#d1fae5;color:#065f46}.save{color:#047857;font-weight:700;white-space:nowrap}.dark .save{color:#34d399}
.head{background:#fff;border-bottom:1px solid #e2e8f0;padding:16px 28px}.brand{display:flex;align-items:center;gap:10px;font-size:22px;font-weight:800}
.brand span.s{width:36px;height:36px;padding:7px;border-radius:10px;background:#ecfdf5;color:#059669}
nav{display:flex;gap:6px;background:#fff;border-bottom:1px solid #e2e8f0;padding:8px 22px;overflow-x:auto}
nav a{padding:9px 16px;border-radius:12px;color:#475569;text-decoration:none;font-weight:600;white-space:nowrap}nav a.on{background:#0f172a;color:#fff}
.tab{padding:26px 28px 44px;display:flex;flex-direction:column;gap:16px;animation:in .35s both}.num{font-size:34px;font-weight:800;line-height:1.2}
.navy{background:#0f172a;color:#fff;border-color:#0f172a}.navy .soft{color:#a8b5c9}.bar{height:12px;border-radius:9px;background:#e2e8f0;overflow:hidden}
.bar i{display:block;height:100%;background:#10b981;border-radius:9px}.off{opacity:.55}.off h3{text-decoration:line-through}
.cal{display:grid;grid-template-columns:repeat(7,1fr);gap:6px}.cal div{min-height:74px;background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:6px 8px;font-size:14px}
.cal .d{min-height:0;background:none;border:0;text-align:center;font-weight:700;color:#64748b}.cal .today{border:2px solid #059669}
.cal b{display:block;color:#fff;border-radius:6px;padding:1px 6px;font-size:12px;margin-top:4px;overflow:hidden;text-overflow:ellipsis}
.donut{width:160px;height:160px;border-radius:50%;display:grid;place-items:center;flex:none}.donut div{background:#fff;width:104px;height:104px;border-radius:50%;display:grid;place-items:center;font-weight:800;font-size:20px}
.dot{width:12px;height:12px;border-radius:4px;display:inline-block;margin-right:8px}table{width:100%;border-collapse:collapse}th{text-align:left;font-size:13px;color:#64748b}th,td{padding:9px 8px;border-bottom:1px solid #e9eef5}
@media(max-width:640px){.cal{gap:3px}.cal b{font-size:10px;padding:1px 3px}.cal div{padding:4px}th,td{padding:8px 4px;font-size:14px}.screen{padding:30px 20px}.two,.three{grid-template-columns:1fr}.huge{font-size:56px}.tab{padding:20px 16px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
"""


def rupees(x):
    return f"₹{x:,.0f}"


def days_left(s, today):
    left = (s.next_due - today).days
    return "due now" if left <= 0 else f"in {left} day{'s' * (left != 1)}"


def button(action, label, fields=None, style=""):
    """A small form with one button. Used for every action on the website."""
    hidden = "".join(f"<input type='hidden' name='{k}' value='{escape(v, quote=True)}'>"
                     for k, v in (fields or {}).items())
    return f"<form method='post' action='{action}'>{hidden}<button class='{style}'>{label}</button></form>"


def logo(merchant):
    return (f"<span class='logo' style='background:{COLOURS[category_of(merchant)]}'>"
            f"{escape(merchant[:1])}</span>")


def frame(body, label, dark=False, extra_head=""):
    """The part that is the same on every screen."""
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">{extra_head}
<title>SubAudit</title><style>{CSS}</style></head><body><div class="app {'dark' if dark else ''}">
<div class="strip"><span>{escape(label)}</span>{button('/restart', 'Start again')}</div>{body}</div></body></html>"""


# ---------------------------------------------------------------- first screens

def landing(d):
    people = Counter(p.member for p in d.payments)
    boxes = "".join(f"<div class='mini'><b>{escape(m)}</b><br><span class='soft'>{n} payments</span></div>"
                    for m, n in people.items())
    title = "Sharma family (sample)" if d.demo else "Your payments"
    return frame(f"""<div class="screen mid" style="gap:20px;background:linear-gradient(#ecfdf5,#fff 45%)">
<div class="shield">{SHIELD}</div><h1>Sub<span class="green">Audit</span></h1>
<span class="tag">Subscription leak finder</span>
<h2 style="max-width:640px">How much money is your family losing on forgotten apps?</h2>
<p class="soft" style="max-width:520px">Apps charge every month by themselves. SubAudit finds them and shows what to cancel.</p>
<div class="card w" style="text-align:left"><div class="between" style="margin-bottom:14px"><h3>{title}</h3>
<span class="pill">{len(people)} member{'s' * (len(people) != 1)}</span></div><div class="two">{boxes}</div>
<div class="between" style="margin-top:16px"><span class="soft">Payments to check</span><b>{len(d.payments)}</b></div></div>
<a class="btn go w" href="/connect">Check my family's leaks &rarr;</a></div>""", d.label)


def connect(d):
    def option(value, title, text, checked=False):
        return (f"<label class='pick'><div class='card'><h3><input type='radio' name='source' value='{value}'"
                f"{' checked' if checked else ''}>{title}</h3><p class='soft'>{text}</p></div></label>")
    now = option("current", "Gmail receipts", "Already read from your Gmail.", True) if d.from_gmail else ""
    error = f"<p class='leak'><b>{escape(d.error)}</b></p>" if d.error else ""
    return frame(f"""<div class="screen"><form method="post" action="/scan" class="stack w" style="margin:auto">
<div><span class="tag">Step 1 of 4: choose data</span></div><h2>What would you like to check?</h2>
<p class="soft">SubAudit reads payments and looks for the ones that repeat.</p>{error}{now}
{option("demo", "Sample family", "A sample bank statement and sample email receipts for 4 people.", not d.from_gmail)}
{option("csv", "My bank statement", "Paste rows below. The first line must be: Date, Description, Debit")}
<textarea name="csv" rows="3" aria-label="Bank statement rows" placeholder="Date,Description,Debit&#10;2026-12-05,NETFLIX COM,149"></textarea>
<p class="soft">To check a real Gmail inbox, start the program with <b>python3 app.py --gmail</b></p>
<button class="go">Run leak check &rarr;</button></form></div>""", d.label, dark=True)


def scanning(d):
    banks = sum(p.source == "bank" for p in d.payments)
    shops = len({(p.member, p.merchant) for p in d.payments})
    steps = [f"Read {banks} bank payments and {len(d.payments) - banks} email receipts",
             "Cleaned the messy bank names",
             f"Grouped them by person and shop: {shops} groups",
             "Measured the days between payments",
             "Compared the amounts and gave each group a score",
             f"Found {len(d.subs)} subscriptions"]
    log = "".join(f"<p style='animation-delay:{i * .75:.2f}s'>[{i + 1}] {s}</p>" for i, s in enumerate(steps))
    return frame(f"""<div class="screen mid" style="justify-content:center;gap:24px"><div class="ring"></div>
<h2>Scanning your payments...</h2><p class="soft">A subscription repeats at regular gaps for the same amount.</p>
<div class="card w log">{log}</div><a class="soft" href="/usage">Continue</a></div>""",
                 d.label, dark=True, extra_head="<meta http-equiv='refresh' content='6;url=/usage'>")


def usage(d):
    rows = "".join(f"""<label class="pick"><div class="card between"><div class="who">{logo(s.merchant)}
<div><h3>{escape(s.merchant)}</h3><span class="soft">{escape(s.member)}, {rupees(s.amount)} {s.cycle}</span></div></div>
<span><input type="checkbox" name="unused" value="{escape(s.key, quote=True)}"{' checked' if s.unused else ''}>Not used</span>
</div></label>""" for s in d.subs) or "<div class='card'>No subscriptions found in these payments.</div>"
    return frame(f"""<div class="screen"><form method="post" action="/usage" class="stack w" style="margin:auto">
<div><span class="tag">Step 2 of 4: your answer</span></div><h2>We found {len(d.subs)} subscriptions. Which ones does nobody use?</h2>
<p class="soft">A bank statement can't show if an app is being used, so we ask you.</p>{rows}
<button class="go">Show my leaks &rarr;</button></form></div>""", d.label, dark=True)


def reveal(d):
    kinds = Counter(a["kind"] for a in d.advice)
    notes = {"Not used": "Money goes out, but nobody opens the app.",
             "Paid twice": "People pay separately when one family plan is cheaper.",
             "Similar apps": "One person pays for two apps that do a similar job."}
    found = "".join(f"<div class='card between' style='text-align:left'><div><h3>{k}</h3><span class='soft'>{notes[k]}</span></div>"
                    f"<span class='pill'>{n} found</span></div>" for k, n in kinds.items())
    if d.all_saving:
        head = f"Your family is losing <span class='leak'>{rupees(d.all_saving)}</span> every month"
    else:
        head = "Good news. We found no wasted money"
    return frame(f"""<div class="screen mid" style="gap:20px"><span class="tag">Step 3 of 4: result</span>
<h2 style="max-width:600px;font-size:38px">{head}</h2>
<div class="card w" style="padding:30px"><span class="soft">Leak every month</span><div class="huge">{rupees(d.all_saving)}</div>
<span class="pill red" style="font-size:16px">That is {rupees(d.all_saving * 12)} a year</span></div>
<div class="stack w">{found}</div><a class="btn go w" href="/wins">See how to fix it &rarr;</a></div>""", d.label, dark=True)


def advice_cards(d, back):
    cards = ""
    for a in d.advice:
        done = a["id"] in d.fixed
        money = f"Save {rupees(a['saving'])} a month" if a["saving"] else "Your choice"
        label = "Undo" if done else ("Mark as fixed" if a["saving"] else "Mark as checked")
        cards += f"""<div class="card between {'off' if done else ''}"><div>
<span class="pill {'ok' if done else ''}">{'Done' if done else a['kind']}</span>
<h3 style="margin:8px 0 2px">{escape(a['title'])}</h3><p class="soft">{escape(a['why'])}</p><span class="save">{money}</span></div>
{button('/fix', label, {'id': a['id'], 'back': back}, '' if done else 'fix')}</div>"""
    return cards or "<div class='card'>Nothing to fix.</div>"


def wins(d):
    return frame(f"""<div class="screen"><div class="stack w" style="margin:auto">
<div><span class="tag">Step 4 of 4: fix the leaks</span></div><h2>Your quick wins</h2>
<p class="soft">Cancel or combine these in the app itself, then mark them here. SubAudit never cancels anything for you.</p>
{advice_cards(d, '/wins')}<div class="card between"><span>Saved so far</span><b class="save" style="font-size:24px">{rupees(d.saved * 12)} a year</b></div>
<a class="btn go" href="/overview">Open my dashboard &rarr;</a></div></div>""", d.label, dark=True)


# ------------------------------------------------------------------- dashboard

def dashboard(d, tab, body):
    links = "".join(f"<a href='/{key}' class='{'on' if key == tab else ''}'>{name}</a>" for key, name in TABS)
    leak = (f"<span class='pill red'>{rupees(d.leak)} a month leaking</span>" if d.leak
            else "<span class='pill ok'>No leaks left</span>")
    return frame(f"""<div class="head between"><div class="brand"><span class="s">{SHIELD}</span>
<span>Sub<span class="green">Audit</span></span></div>{leak}</div><nav>{links}</nav><div class="tab">{body}</div>""", d.label)


def overview(d):
    good = 100 if not d.total else round(100 * (d.total - d.leak) / d.total)
    soon = [s for s in d.subs if (s.next_due - d.today).days <= 7 and "cancel:" + s.key not in d.fixed]
    alerts = "".join(f"<div class='card between'><div class='who'>{logo(s.merchant)}<div><h3>{escape(s.merchant)} will charge {rupees(s.amount)}</h3>"
                     f"<span class='soft'>{escape(s.member)}, {s.next_due:%d %B}, {days_left(s, d.today)}</span></div></div>"
                     f"<span class='pill red'>Due soon</span></div>" for s in soon) or "<div class='card'>Nothing is due in the next 7 days.</div>"
    return dashboard(d, "overview", f"""<div class="three"><div class="card navy"><span class="soft">Monthly spend</span>
<div class="num">{rupees(d.total)}</div></div><div class="card navy"><span class="soft">Leaking every month</span><div class="num leak">{rupees(d.leak)}</div></div>
<div class="card navy"><span class="soft">Saved in a year</span><div class="num" style="color:#34d399">{rupees(d.saved * 12)}</div></div></div>
<div class="card"><div class="between" style="margin-bottom:10px"><h3>Well-spent money</h3><b>{good}%</b></div><div class="bar"><i style="width:{good}%"></i></div></div>
<h3>Quick wins</h3>{advice_cards(d, '/overview')}<h3>Payment alerts</h3>{alerts}""")


def subscriptions(d):
    rows = "".join(f"""<div class="card between {'off' if s.unused else ''}"><div class="who">{logo(s.merchant)}<div><h3>{escape(s.merchant)}</h3>
<span class="soft">{escape(s.member)}, found in {escape(s.sources)}</span></div></div><div><b>{rupees(s.amount)}</b> <span class="soft">{s.cycle}</span><br>
<span class="soft">Next: {s.next_due:%d %b}</span></div>{button('/toggle', 'Undo' if s.unused else 'Not used', {'key': s.key, 'back': '/subscriptions'})}</div>"""
                   for s in d.subs) or "<div class='card'>No subscriptions found.</div>"
    return dashboard(d, "subscriptions", f"<div class='between'><h2>{len(d.subs)} subscriptions</h2><b>{rupees(d.total)} a month</b></div>{rows}")


def calendar_tab(d):
    months = Counter((s.next_due.year, s.next_due.month) for s in d.subs)
    year, month = months.most_common(1)[0][0] if months else (d.today.year, d.today.month)
    cells = "".join(f"<div class='d'>{n}</div>" for n in calendar.day_abbr)
    for week in calendar.Calendar().monthdatescalendar(year, month):
        for day in week:
            if day.month != month:
                cells += "<div style='visibility:hidden'></div>"
                continue
            due = "".join(f"<b style='background:{COLOURS[category_of(s.merchant)]}' title='{escape(s.member, quote=True)}'>"
                          f"{escape(s.merchant)} {rupees(s.amount)}</b>" for s in d.subs if s.next_due == day)
            cells += f"<div class='{'today' if day == d.today else ''}'>{day.day}{due}</div>"
    total = sum(s.amount for s in d.subs if (s.next_due.year, s.next_due.month) == (year, month))
    return dashboard(d, "calendar", f"""<div class="card navy between"><div><span class="soft">Expected payments</span><div class="num">{rupees(total)}</div></div>
<h3>{calendar.month_name[month]} {year}</h3></div><div class="cal">{cells}</div>
<p class="soft">Dates are estimated from past payments. Today has a green border.</p>""")


def insights(d):
    spend = Counter()
    for s in d.subs:
        spend[category_of(s.merchant)] += s.monthly_cost
    slices, keys, start = [], "", 0
    for group, value in spend.most_common():
        end = start + 360 * value / d.total
        slices.append(f"{COLOURS[group]} {start:.1f}deg {end:.1f}deg")
        keys += f"<p><span class='dot' style='background:{COLOURS[group]}'></span>{group} <b>{rupees(value)}</b></p>"
        start = end
    rows = "".join(f"<tr><td>{escape(s.merchant)}<br><span class='soft'>{escape(s.member)}</span></td><td>{s.times_paid}</td>"
                   f"<td>{s.regularity:.0%}</td><td>{s.stability:.0%}</td><td><b>{s.score:.0%}</b></td></tr>" for s in d.subs)
    return dashboard(d, "insights", f"""<div class="card"><h3 style="margin-bottom:16px">Spend by type, per month</h3><div class="who" style="gap:34px">
<div class="donut" style="background:conic-gradient({','.join(slices) or '#e2e8f0 0deg 360deg'})"><div>{rupees(d.total)}</div></div><div class="stack">{keys}</div></div></div>
<div class="card"><h3>Why we call these subscriptions</h3><p class="soft" style="margin:4px 0 10px">Score = half for regular dates + half for steady amounts. 75% or more is a subscription.</p>
<table><tr><th>Service</th><th>Payments</th><th>Regular dates</th><th>Steady amounts</th><th>Score</th></tr>{rows}</table></div>""")


def family(d):
    people = {}
    for p in d.payments:
        people.setdefault(p.member, [])
    for s in d.subs:
        people[s.member].append(s)
    biggest = max((sum(s.monthly_cost for s in v) for v in people.values()), default=0) or 1
    cards = ""
    for name, subs in people.items():
        cost = sum(s.monthly_cost for s in subs)
        apps = ", ".join(escape(s.merchant) for s in subs) or "No subscriptions"
        cards += f"""<div class="card"><div class="between"><div class="who"><span class="logo" style="background:#4f46e5">{escape(name[:1])}</span>
<div><h3>{escape(name)}</h3><span class="soft">{apps}</span></div></div><b>{rupees(cost)} a month</b></div>
<div class="bar" style="margin-top:14px"><i style="width:{100 * cost / biggest:.0f}%;background:#4f46e5"></i></div></div>"""
    return dashboard(d, "family", f"<h2>Who pays for what</h2>{cards}")


SCREENS = {"/": landing, "/connect": connect, "/scanning": scanning, "/usage": usage, "/reveal": reveal,
           "/wins": wins, "/overview": overview, "/subscriptions": subscriptions, "/calendar": calendar_tab,
           "/insights": insights, "/family": family}
