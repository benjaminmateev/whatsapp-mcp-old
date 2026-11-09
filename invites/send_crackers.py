#!/usr/bin/env python3
"""Crackers-Nachricht Sa 26.09. Nachricht 1 (mit Link-Vorschau) + Nachricht 2 (Weiterleiten).
Probelauf per Default. --send sendet. --test JID schickt nur an diese Nummer (kein Log)."""
import argparse, csv, json, random, time
from pathlib import Path
from send_reminder import rpc, connect, call, first_name

HERE = Path(__file__).parent
T = json.load(open(HERE / "texts_crackers.json"))
SENT = HERE / "sent_crackers.log"

def msg1(row, i):
    v = T[row["lang"]][i % len(T[row["lang"]])]
    n = first_name(row["name"], row["jid"])
    return v.format(name=n) if n else v.replace("{name}, ", "Hey, ", 1).replace("{name}", "")

def send_one(sid, row, i):
    call(sid, "send_link", {"chat_jid": row["jid"], "text": msg1(row, i)})
    time.sleep(random.uniform(3, 6))
    call(sid, "send_link", {"chat_jid": row["jid"], "text": T["FWD"][row["lang"]]})  # IG-Vorschau

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--send", action="store_true")
    ap.add_argument("--test", help="JID: nur an diese Nummer, beide DE-Varianten")
    args = ap.parse_args()
    if args.test:
        sid = connect()
        for lang in ("DE", "EN"):
            send_one(sid, {"name": "Ben Mateev", "lang": lang, "jid": args.test}, 0)
            time.sleep(5)
        print("Test gesendet: DE + EN, jeweils Nachricht 1 + Weiterleitungs-Block")
        return
    done = set(SENT.read_text().split()) if SENT.exists() else set()
    queue = [r for r in csv.DictReader(open(HERE / "recipients_crackers.csv")) if r["jid"] not in done]
    print(f"{'SENDEN' if args.send else 'PROBELAUF'}: {len(queue)} Empfänger, bereits gesendet: {len(done)}")
    if not args.send:
        for i, r in enumerate(queue):
            print(f"  {first_name(r['name'], r['jid']) or '(kein Name)':<14} {r['lang']}  v1  {r['jid']}")
        return
    sid = connect(); ok = fail = 0
    for i, r in enumerate(queue, 1):
        try:
            send_one(sid, r, i - 1)
            with SENT.open("a") as f: f.write(r["jid"] + "\n")
            ok += 1; print(f"[{i}/{len(queue)}] ok   {r['name']} ({r['lang']})", flush=True)
        except Exception as e:
            fail += 1; print(f"[{i}/{len(queue)}] FEHLER {r['name']}: {e}", flush=True); sid = connect()
        if i < len(queue): time.sleep(random.uniform(15, 30))
    print(f"\nfertig: {ok} gesendet, {fail} Fehler")

if __name__ == "__main__":
    main()
