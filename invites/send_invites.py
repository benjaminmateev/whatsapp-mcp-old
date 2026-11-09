#!/usr/bin/env python3
"""Paced Happy Tunes invite sender. Dry-run unless --send."""
import argparse, csv, json, random, re, sys, time, urllib.request
from pathlib import Path

from texts import DE, EN, FORWARD

VARIANTS = {"DE": DE, "EN": EN}


# People whose greeting name isn't the first word of their contact name.
NAME_OVERRIDES = {
    "491772808806@s.whatsapp.net": "Cookie",   # Cookie Heinz Gindullis
    "4915165722954@s.whatsapp.net": "Xu",      # Chanyu Xu - goes by her last name
}


def first_name(raw, jid=None):
    """First name for the greeting, or '' when there's nothing usable."""
    if jid and jid in NAME_OVERRIDES:
        return NAME_OVERRIDES[jid]
    n = re.sub(r"[\U0001F300-\U0001FAFF☀-➿]", "", raw)      # strip emoji
    n = re.sub(r"[^\w\s'\-]", " ", n, flags=re.UNICODE).strip()
    n = re.sub(r"\s+", " ", n)
    if not n:
        return ""
    f = n.split(" ")[0]
    if len(f) < 2 or not f.replace("-", "").replace("'", "").isalpha():
        return ""
    return f[0].upper() + f[1:]                      # 'coralyn' -> 'Coralyn'


def invite_text(row, i):
    """Variant i, rotated, with the name filled in.

    No first name -> fall back to a neutral opener rather than 'Hey !'.
    """
    v = VARIANTS[row["lang"]][i % len(VARIANTS[row["lang"]])]
    name = first_name(row["name"], row.get("jid"))
    if name:
        return v.format(name=name)
    text = v.format(name="__X__")
    # drop the name from the greeting: "Hey __X__!" -> "Hey!", "__X__!" -> "Hey!"
    text = re.sub(r"^Hey __X__([,!])", r"Hey\1", text)
    text = re.sub(r"^__X__([,!])", r"Hey\1", text)
    return text.replace("__X__", "")

URL = "http://127.0.0.1:8080/mcp/45025eb94e82e7b89ee67467ce4a9d17b40b8744bc03a17942e18d65cd3ae850"
HERE = Path(__file__).parent
SENT_LOG = HERE / "sent.log"          # one JID per line; the resume/dedupe record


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
                                "clientInfo": {"name": "invites", "version": "1"}}, want_session=True)
    rpc("notifications/initialized", None, session=sid)
    return sid


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=str(HERE / "invite_list.csv"))
    ap.add_argument("--image", required=True, help="absolute path ON THE SERVER")
    ap.add_argument("--tier", default="A", help="comma-separated, e.g. A or A,B")
    ap.add_argument("--limit", type=int, default=30, help="max sends this run")
    ap.add_argument("--min-gap", type=float, default=45)
    ap.add_argument("--max-gap", type=float, default=90)
    ap.add_argument("--send", action="store_true", help="actually send (default: dry run)")
    ap.add_argument("--show", action="store_true", help="dry run: print the full first message")
    args = ap.parse_args()

    if not Path(args.image).is_file():
        sys.exit(f"image not found on this machine: {args.image}")

    tiers = {t.strip().upper() for t in args.tier.split(",")}
    sent = set(SENT_LOG.read_text().split()) if SENT_LOG.exists() else set()

    with open(args.csv) as f:
        queue = [r for r in csv.DictReader(f)
                 if r["tier"] in tiers and r["jid"] not in sent][:args.limit]

    if not queue:
        print("nothing to send (all done, or no match)")
        return

    print(f"{'SENDING' if args.send else 'DRY RUN'}: {len(queue)} people, "
          f"tier {sorted(tiers)}, {sum(1 for r in queue if r['lang']=='DE')} DE / "
          f"{sum(1 for r in queue if r['lang']=='EN')} EN")
    print(f"already sent: {len(sent)}\n")

    if not args.send:
        for i, r in enumerate(queue):
            name = first_name(r["name"], r["jid"]) or "(no name)"
            print(f"  {name:<14} {r['lang']}  v{i % 10 + 1:<3} {r['jid']}")
        if args.show:
            r = queue[0]
            print("\n--- message 1 (image caption) ---\n" + invite_text(r, 0))
            print("\n--- message 2 (forwardable) ---\n" + FORWARD[r["lang"]])
        est = len(queue) * (args.min_gap + args.max_gap) / 2 / 60
        print(f"\nest. {est:.0f} min. Re-run with --send to go.")
        return

    ok = fail = 0
    sid = connect()
    for i, r in enumerate(queue, 1):
        name = first_name(r["name"], r["jid"]) or "(no name)"
        try:
            res = rpc("tools/call", {"name": "send_image", "arguments": {
                "chat_jid": r["jid"], "image_path": args.image,
                "caption": invite_text(r, i - 1)}}, session=sid)
            txt = res.get("result", {}).get("content", [{}])[0].get("text", "")
            if "successfully" not in txt:
                raise RuntimeError(txt or json.dumps(res)[:200])

            time.sleep(random.uniform(3, 7))   # beat between the two messages
            res = rpc("tools/call", {"name": "send_link", "arguments": {
                "chat_jid": r["jid"], "text": FORWARD[r["lang"]]}}, session=sid)
            txt = res.get("result", {}).get("content", [{}])[0].get("text", "")
            if "successfully" not in txt:
                # invite landed; only the forward block failed, so don't resend the invite
                print(f"[{i}/{len(queue)}] partial {name}: forward block failed", flush=True)

            with SENT_LOG.open("a") as f:      # append per send, so a crash resumes cleanly
                f.write(r["jid"] + "\n")
            ok += 1
            print(f"[{i}/{len(queue)}] ok   {name} ({r['lang']}, v{(i-1) % 10 + 1})", flush=True)
        except Exception as e:
            fail += 1
            print(f"[{i}/{len(queue)}] FAIL {name}: {e}", flush=True)
            sid = connect()                    # session may have died; reconnect
        if i < len(queue):
            gap = random.uniform(args.min_gap, args.max_gap)
            print(f"        waiting {gap:.0f}s", flush=True)
            time.sleep(gap)

    print(f"\ndone: {ok} sent, {fail} failed, {len(sent)+ok} total to date")


if __name__ == "__main__":
    main()
