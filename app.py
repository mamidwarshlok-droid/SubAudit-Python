"""app.py - runs the SubAudit website.

Run the demo:        python3 app.py
Read your own Gmail: python3 app.py --gmail
Then open http://localhost:8000
"""
import argparse
import getpass
import imaplib
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace
from urllib.parse import parse_qs

import sample_data
from auditor import run_audit
from detector import find_subscriptions
from pages import SCREENS
from readers import read_bank_csv, read_email_folder, read_gmail

# Everything the website remembers. It is lost when the program stops.
STATE = {"payments": [], "unused": set(), "fixed": set(), "error": "",
         "source": "demo", "gmail": []}


def use(payments, source):
    """Start fresh with a new list of payments."""
    STATE.update(payments=payments, source=source, unused=set(), fixed=set(), error="")


def load_demo():
    sample_data.make_sample_data()
    text = (sample_data.DATA / "bank_statement.csv").read_text(encoding="utf-8")
    use(read_bank_csv(text) + read_email_folder(sample_data.DATA / "emails", "Amit"), "demo")


def restart():
    use(STATE["gmail"], "gmail") if STATE["gmail"] else load_demo()


def page_data():
    """Runs the detector and the auditor, and collects what a screen needs."""
    today = date.today()
    subs = find_subscriptions(STATE["payments"], today)
    for s in subs:
        s.unused = s.key in STATE["unused"]
    audit = run_audit(subs)
    saved = sum(a["saving"] for a in audit["advice"] if a["id"] in STATE["fixed"])
    labels = {"demo": "Demo: sample family, not real people", "csv": "Your bank statement",
              "gmail": "Your Gmail receipts"}
    return SimpleNamespace(
        today=today, payments=STATE["payments"], subs=subs, advice=audit["advice"],
        total=audit["total"], all_saving=audit["saving"], saved=saved,
        leak=audit["saving"] - saved, fixed=STATE["fixed"], error=STATE["error"],
        demo=STATE["source"] == "demo", from_gmail=STATE["source"] == "gmail",
        label=labels[STATE["source"]])


def handle_action(path, form):
    """Does what a button asks for. Returns the next screen to show."""
    first = {name: values[0] for name, values in form.items()}
    back = first.get("back", "/")
    back = back if back in SCREENS else "/"
    if path == "/restart":
        restart()
        return "/"
    if path == "/scan":
        if first.get("source") == "csv":
            try:
                use(read_bank_csv(first.get("csv", "")), "csv")
            except ValueError as problem:
                STATE["error"] = f"Could not read that. {problem}"
                return "/connect"
        elif first.get("source") == "demo":
            load_demo()
        STATE["error"] = ""
        return "/scanning"
    if path == "/usage":
        STATE["unused"] = set(form.get("unused", []))
        return "/reveal"
    if path == "/toggle":
        key = first.get("key", "")
        STATE["unused"] ^= {key}                  # add it, or remove it
        STATE["fixed"].discard("cancel:" + key)
    if path == "/fix":
        STATE["fixed"] ^= {first.get("id", "")}
    return back


class Website(BaseHTTPRequestHandler):
    def do_GET(self):
        screen = SCREENS.get(self.path)
        if screen is None:
            self.send_error(404)
            return
        page = screen(page_data()).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(page)

    def do_POST(self):
        size = int(self.headers.get("Content-Length", 0))
        form = parse_qs(self.rfile.read(size).decode("utf-8"))
        next_screen = handle_action(self.path, form)
        self.send_response(303)
        self.send_header("Location", next_screen)
        self.end_headers()

    def log_message(self, *args):
        pass                                      # keep the terminal quiet


def load_gmail():
    print("Gmail is opened read-only. Use a Google App Password, not your normal password.")
    address = input("Gmail address: ").strip()
    password = getpass.getpass("App password (hidden while typing): ")
    print("Reading receipts, please wait...")
    try:
        STATE["gmail"] = read_gmail(address, password)
    except imaplib.IMAP4.error as problem:
        raise SystemExit(f"Gmail did not accept this: {problem}")
    except OSError as problem:
        raise SystemExit(f"Could not connect to Gmail: {problem}")
    if not STATE["gmail"]:
        raise SystemExit("No payment receipts were found in this inbox.")
    use(STATE["gmail"], "gmail")


if __name__ == "__main__":
    options = argparse.ArgumentParser(description="SubAudit")
    options.add_argument("--gmail", action="store_true", help="read your own Gmail")
    options.add_argument("--port", type=int, default=8000)
    options.add_argument("--no-browser", action="store_true")
    args = options.parse_args()
    load_gmail() if args.gmail else load_demo()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Website)
    url = f"http://localhost:{args.port}"
    print(f"SubAudit is running at {url}   (press Ctrl+C to stop)")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
