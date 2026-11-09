#!/usr/bin/env python3
"""Rundnachricht Mittwoch. Gruppe A bekommt zwei Nachrichten, Gruppe B eine.

Dry-run per Default. --send sendet wirklich.
"""
import argparse, csv, json, random, re, sys, time, urllib.request
from pathlib import Path

import texts_mi as T

URL = "http://127.0.0.1:8080/mcp/45025eb94e82e7b89ee67467ce4a9d17b40b8744bc03a17942e18d65cd3ae850"
HERE = Path(__file__).parent
SENT = HERE / "sent_reminder.log"      # eigener Log, unabhängig von der Einladung

VARIANTS = {("A", "DE"): T.A_DE, ("A", "EN"): T.A_EN,
            ("B", "DE"): T.B_DE, ("B", "EN"): T.B_EN}

# Vornamen, die nicht aus dem Kontaktnamen ableitbar sind
OVERRIDES = {
    "491772808806@s.whatsapp.net": "Cookie",   # Cookie Heinz Gindullis
    "4915165722954@s.whatsapp.net": "Xu",      # Chanyu Xu
}


def first_name(name, jid=None):
    """Vorname für die Anrede, oder '' wenn nichts Brauchbares da ist."""
    if jid and jid in OVERRIDES:
        return OVERRIDES[jid]
    n = re.sub(r"[\U0001F300-\U0001FAFF☀-➿]", "", name)
    n = re.sub(r"[^\w\s'\-]", " ", n, flags=re.UNICODE).strip()
    n = re.sub(r"\s+", " ", n)
    if not n:
        return ""
    f = n.split(" ")[0]
    if len(f) < 2 or not f.replace("-", "").replace("'", "").isalpha():
        return ""
    return f[0].upper() + f[1:]


def message(row, i):
    """Variante i für diese Gruppe/Sprache, mit Vornamen gefüllt."""
    var = VARIANTS[(row["group"], row["lang"])]
    v = var[i % len(var)]
    name = first_name(row["name"], row["jid"])
    if name:
        return v.format(name=name)
    # kein brauchbarer Vorname -> Anrede rausnehmen statt "Hey !"
    text = v.format(name="__X__")
    text = re.sub(r"^Hey __X__([,!])", r"Hey\1", text)
    text = re.sub(r"^__X__([,!])", r"Hey\1", text)
    return text.replace("__X__", "").lstrip()


def rpc(method, params, session=None, want_session=False):
    body = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        body["params"] = params
    if method != "notifications/initialized":
        body["id"] = 1
    headers = {"Content-Type": "application/json",
               "Accept": "application/json, text/event-stream"}
    if session:
        headers["Mcp-Session-Id"] = session
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=120) as r:
        sid = r.headers.get("Mcp-Session-Id")
        raw = r.read().decode()
    for line in raw.splitlines():
        if line.startswith("data: "):
            raw = line[6:]
    out = json.loads(raw) if raw.strip() else {}
    return (out, sid) if want_session else out


def connect():
    _, sid = rpc("initialize", {"protocolVersion": "2024-11-05", "capabilities": {},
                                "clientInfo": {"name": "reminder", "version": "1"}}, want_session=True)
    rpc("notifications/initialized", None, session=sid)
    return sid


def call(sid, tool, args):
    res = rpc("tools/call", {"name": tool, "arguments": args}, session=sid)
    txt = res.get("result", {}).get("content", [{}])[0].get("text", "")
    if "successfully" not in txt:
        raise RuntimeError(txt or json.dumps(res)[:200])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(HERE / "recipients_mi.csv"))
    ap.add_argument("--group", default="A,B", help="A, B oder A,B")
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--min-gap", type=float, default=15)
    ap.add_argument("--max-gap", type=float, default=30)
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--show", action="store_true", help="Dry-run: erste Nachricht je Gruppe zeigen")
    args = ap.parse_args()

    groups = {g.strip().upper() for g in args.group.split(",")}
    done = set(SENT.read_text().split()) if SENT.exists() else set()

    with open(args.csv) as f:
        queue = [r for r in csv.DictReader(f)
                 if r["group"] in groups and r["jid"] not in done][:args.limit]
    if not queue:
        print("nichts zu senden (alles erledigt oder kein Treffer)")
        return

    # A zuerst, dann B; innerhalb der Gruppe gemischt, damit Sprachen sich abwechseln
    random.shuffle(queue)
    queue.sort(key=lambda r: r["group"])

    na = sum(1 for r in queue if r["group"] == "A")
    print(f"{'SENDEN' if args.send else 'PROBELAUF'}: {len(queue)} Empfänger "
          f"(A={na} mit Weiterleitungs-Block, B={len(queue)-na} nur eine Nachricht)")
    print(f"bereits gesendet: {len(done)}\n")

    if not args.send:
        for i, r in enumerate(queue):
            print(f"  {r['group']} | {first_name(r['name'], r['jid']) or '(kein Name)':<14} "
                  f"{r['lang']}  v{i % 5 + 1}  {r['jid']}")
        if args.show:
            for grp in sorted(groups):
                ex = next((x for x in queue if x["group"] == grp), None)
                if ex:
                    print(f"\n--- Beispiel Gruppe {grp} ---\n{message(ex, 0)}")
                    if grp == "A":
                        print(f"\n--- Nachricht 2 ---\n{T.FORWARD[ex['lang']]}")
        est = len(queue) * (args.min_gap + args.max_gap) / 2 / 60
        print(f"\nca. {est:.0f} Min. Mit --send wirklich senden.")
        return

    ok = fail = 0
    sid = connect()
    for i, r in enumerate(queue, 1):
        nm = first_name(r["name"], r["jid"]) or r["name"][:14]
        try:
            call(sid, "send_message", {"chat_jid": r["jid"], "text": message(r, i - 1)})
            if r["group"] == "A":
                time.sleep(random.uniform(3, 6))
                call(sid, "send_link", {"chat_jid": r["jid"], "text": T.FORWARD[r["lang"]]})
            with SENT.open("a") as f:      # sofort protokollieren, damit ein Abbruch sauber fortsetzt
                f.write(r["jid"] + "\n")
            ok += 1
            print(f"[{i}/{len(queue)}] ok   {r['group']} {nm} ({r['lang']}, v{(i-1) % 5 + 1})", flush=True)
        except Exception as e:
            fail += 1
            print(f"[{i}/{len(queue)}] FEHLER {r['group']} {nm}: {e}", flush=True)
            sid = connect()
        if i < len(queue):
            gap = random.uniform(args.min_gap, args.max_gap)
            print(f"        warte {gap:.0f}s", flush=True)
            time.sleep(gap)

    print(f"\nfertig: {ok} gesendet, {fail} Fehler, {len(done)+ok} insgesamt")


if __name__ == "__main__":
    main()
