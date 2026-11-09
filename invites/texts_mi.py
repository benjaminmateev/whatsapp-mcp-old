# -*- coding: utf-8 -*-
"""Rundnachricht Mittwoch 23.09. — 5 Varianten je Gruppe/Sprache."""

WA_LINK = "https://wa.me/4917632139268"

# ══ GRUPPE A — an die, die schon zugesagt/reagiert haben ══
A_DE = [
"""{name}, kurzer Zwischenstand 🪩 Wir sind gut gefüllt, aber es ist noch Platz.

Falls du noch jemanden mitbringen willst, sag mir einfach, wie viele ihr seid. Und wenn dir jemand einfällt, der da reinpasst: leite die Nachricht unten weiter, dann kommen sie direkt auf die Liste.

Bis Samstag!""",

"""{name}! Noch drei Tage bis Happy Tunes 🪩 Es ist noch Platz, also: bring gern jemanden mit.

Sag mir einfach kurz, wie viele ihr seid. Und falls du jemanden kennst, der Lust hätte — die Nachricht unten kannst du weiterleiten, damit kommen sie auf die Liste.

Wir sehen uns Samstag!""",

"""Hey {name}, Samstag ist Happy Tunes und du stehst auf der Liste 🪩

Wir haben noch Platz — wenn du jemanden mitbringen magst, schreib mir einfach, wie viele ihr seid. Und die Nachricht unten kannst du an alle weiterleiten, die du gern dabeihättest.

Bis dann!""",

"""{name}, Happy Tunes ist diesen Samstag — und es ist noch Luft nach oben 🪩

Bring mit, wen du willst, sag mir nur vorher kurz, wie viele ihr seid. Falls du jemanden weiterempfehlen magst: die Nachricht unten ist genau dafür gedacht.

Freu mich auf dich!""",

"""Hey {name}! Diesen Samstag geht's los 🪩 Du bist auf der Liste, und es sind noch Plätze frei.

Wenn du Begleitung mitbringst, schreib mir einfach die Anzahl. Und die Nachricht unten darfst du gern an Leute weiterleiten, die dazupassen — die kommen dann auch drauf.

Bis Samstag!""",
]

A_EN = [
"""{name}, quick update 🪩 We're filling up nicely, but there's still room.

If you want to bring someone, just tell me how many of you there'll be. And if someone comes to mind who'd fit right in — forward the message below and they'll get straight on the list.

See you Saturday!""",

"""{name}! Three days to Happy Tunes 🪩 Still room, so bring someone along if you like.

Just let me know how many of you there'll be. And if you know someone who'd enjoy it, the message below is made for forwarding — that puts them on the list.

See you Saturday!""",

"""Hey {name}, Happy Tunes is this Saturday and you're on the list 🪩

We've still got room — if you're bringing anyone, just tell me how many. And feel free to forward the message below to anyone you'd like there.

See you then!""",

"""{name}, Saturday is Happy Tunes, and there's still space 🪩

Bring whoever you want, just give me a heads-up on numbers. If you'd like to pass it on to someone — the message below is exactly for that.

Looking forward to it!""",

"""Hey {name}! This Saturday's the night 🪩 You're on the list, and there are still spots left.

If you bring company, just send me the number. And the message below is yours to forward to anyone who'd fit right in.

See you Saturday!""",
]

# ══ GRUPPE B — an die, die noch nicht geantwortet haben ══
# Kurz halten: sie haben die vollständige Einladung schon.
B_DE = [
"""{name}, Happy Tunes ist diesen Samstag 🪩 Falls du noch nichts vorhast — es sind noch Plätze frei, sag einfach kurz Bescheid und du stehst auf der Liste.""",

"""Hey {name}! Kurze Erinnerung: Samstag ist Happy Tunes im Cookies 🪩 Noch Plätze frei — ein kurzes Ja von dir reicht, dann setz ich dich drauf.""",

"""{name}, diesen Samstag im Cookies 🪩 Falls du Zeit hast: schreib mir einfach kurz, dann stehst du auf der Liste.""",

"""Hey {name}, Happy Tunes steigt am Samstag 🪩 Wäre schön, dich zu sehen — sag kurz Bescheid, dann bist du auf der Liste.""",

"""{name}! Samstag, Cookies, ab 22 Uhr 🪩 Es ist noch Platz — melde dich einfach kurz, dann setz ich dich auf die Liste.""",
]

B_EN = [
"""{name}, Happy Tunes is this Saturday 🪩 If you're still free — there's room, just say the word and you're on the list.""",

"""Hey {name}! Quick reminder: Happy Tunes is this Saturday at Cookies 🪩 Still got room — one word from you and you're on the list.""",

"""{name}, this Saturday at Cookies 🪩 If you're around, just drop me a line and I'll put you on the list.""",

"""Hey {name}, Happy Tunes is happening Saturday 🪩 Would be great to see you — just say the word and you're on the list.""",

"""{name}! Saturday, Cookies, from 10pm 🪩 There's still room — just let me know and I'll add you to the list.""",
]

# ══ Weiterleitungs-Block — nur für Gruppe A, als zweite Nachricht ══
FORWARD = {
"DE": """👇 Zum Weiterleiten — der Link unten ist für deine Freunde, nicht für dich

🪩 HAPPY TUNES — Sa 26.09., ab 22 Uhr
Cookies Bar, Behrenstraße 55, Berlin-Mitte
House, Disco & Funk mit Topgun Tunes
Opening: Silvanowicz · dazu Martin Kaelble
Eintritt frei, aber nur mit Anmeldung.

Auf die Gästeliste? Schreib Ben direkt, Name genügt:
""" + WA_LINK,

"EN": """👇 To forward — the link below is for your friends, not for you

🪩 HAPPY TUNES — Sat 26 Sept, from 10pm
Cookies Bar, Behrenstraße 55, Berlin-Mitte
House, disco & funk with Topgun Tunes
Opening set: Silvanowicz · plus Martin Kaelble
Free entry, but you need to be on the list.

Want on the guest list? Message Ben directly, name is enough:
""" + WA_LINK,
}
