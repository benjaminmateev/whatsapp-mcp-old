# -*- coding: utf-8 -*-
"""Invite copy. {name} is the recipient's first name.

Two messages per person:
  1. image + personal invite (variant, no link -> no bulk-URL spam signal)
  2. the forwardable block (carries the wa.me link)

10 DE + 10 EN variants. Rotation keeps any two neighbours in the list from
getting a byte-identical message, which is also what keeps WhatsApp calm.
"""

WA_LINK = "https://wa.me/4917632139268"
IG_LINK = "https://www.instagram.com/p/DdO_MqzMyXT/"

# --- message 1: personal invite, sent as the image caption -------------------

DE = [
"""Hey {name}! Am 26. September gibt's wieder Happy Tunes im Cookies. Würde mich freuen, dich zu sehen! Silvanowicz spielt das Opening, danach House, Disco und Funk mit Topgun Tunes. Wir starten um 22 Uhr und tanzen, solange wir können 🪩

Reagier mit 🪩, dann setz ich dich auf die Liste — Eintritt frei, aber nur mit Anmeldung. Und bring mit, wen du willst, sag mir einfach, wie viele ihr seid.

Wir sehen uns auf der Tanzfläche! 🪩""",

"""{name}! Happy Tunes geht in die nächste Runde: 26. September, Cookies. Silvanowicz macht das Opening, danach House, Disco und Funk von mir. Ab 22 Uhr, und wir tanzen, solange wir können 🪩

Schick mir ein 🪩 und du stehst auf der Liste — Eintritt frei, aber nur mit Anmeldung. Bring mit, wen du magst, sag mir nur kurz, wie viele ihr seid.

Bis bald in unserer Lieblings-Seitenstraße in Mitte! 🪩""",

"""Hey {name}, am 26.09. ist wieder Happy Tunes im Cookies und ich hätte dich gern dabei. Silvanowicz eröffnet, dann übernehme ich mit House, Disco und Funk. Los geht's um 22 Uhr 🪩

Ein 🪩 von dir reicht, dann bist du auf der Liste — Eintritt frei, aber du solltest draufstehen. Wen du mitbringen willst, bring mit, schreib mir einfach, wie viele ihr seid.

Wir sehen uns im Cookies! 🪩""",

"""{name}, save the date: 26. September, Happy Tunes im Cookies. Silvanowicz spielt das Opening, danach House, Disco und Funk mit Topgun Tunes. Ab 22 Uhr, bis die Füße aufgeben 🪩

Reagier mit 🪩 und ich setz dich auf die Liste — Eintritt frei, aber nur mit Anmeldung. Bring mit, wen du willst, sag mir nur wie viele.

Bis dahin — und dann auf die Tanzfläche! 🪩""",

"""Hey {name}! Der 26. September gehört Happy Tunes — Cookies, wie immer. Silvanowicz übernimmt das Opening, danach House, Disco und Funk von Topgun Tunes. Ab 22 Uhr 🪩

Schick ein 🪩, dann bist du auf der Liste — Eintritt frei, aber nur mit Anmeldung. Und bring ruhig Leute mit, schreib mir, wie viele ihr seid.

Wir sehen uns in der Behrenstraße! 🪩""",

"""{name}! Am 26.09. machen wir wieder Happy Tunes im Cookies und du solltest dabei sein. Opening von Silvanowicz, dann House, Disco und Funk mit mir. Start 22 Uhr, Ende offen 🪩

Ein 🪩 und du stehst auf der Liste — Eintritt frei, aber nur mit Anmeldung. Bring mit, wen du willst, sag mir nur, wie viele ihr seid.

Bis Samstag im Cookies! 🪩""",

"""Hey {name}, es ist wieder so weit: Happy Tunes am 26. September im Cookies. Silvanowicz spielt das Opening, dann House, Disco und Funk mit Topgun Tunes. Ab 22 Uhr tanzen wir, solange wir können 🪩

Reagier mit 🪩, dann setz ich dich auf die Liste — Eintritt frei, aber du solltest draufstehen. Wen du mitbringen magst, bring mit, schreib mir kurz, wie viele ihr seid.

Wir sehen uns auf der Tanzfläche! 🪩""",

"""{name}, 26. September, Cookies, Happy Tunes — würde mich freuen, dich zu sehen! Silvanowicz eröffnet, danach House, Disco und Funk von mir. Ab 22 Uhr 🪩

Schick mir ein 🪩 für die Liste — Eintritt frei, aber nur mit Anmeldung. Bring mit, wen du willst, sag mir einfach wie viele ihr seid.

Bis bald in der Hinterhof-Bar unseres Vertrauens! 🪩""",

"""Hey {name}! Happy Tunes ist zurück — 26. September im Cookies. Das Opening macht Silvanowicz, danach House, Disco und Funk mit Topgun Tunes. Wir starten um 22 Uhr 🪩

Ein 🪩 von dir und du bist auf der Liste — Eintritt frei, aber nur mit Anmeldung. Und bring mit, wen du dabeihaben willst, schreib mir, wie viele ihr seid.

Wir sehen uns im Cookies! 🪩""",

"""{name}! Am 26.09. steigt Happy Tunes im Cookies und ich hätte dich gern dabei. Silvanowicz spielt das Opening, dann übernehme ich mit House, Disco und Funk. Ab 22 Uhr, solange wir können 🪩

Reagier mit 🪩 für die Liste — Eintritt frei, aber nur mit Anmeldung. Bring mit, wen du magst, sag mir nur, wie viele ihr seid.

Bis dann, auf der Tanzfläche! 🪩""",
]

EN = [
"""Hey {name}! Happy Tunes is back at Cookies on September 26 and I'd love to see you there. Silvanowicz opens, then house, disco and funk with Topgun Tunes. We start at 10pm and dance for as long as we can 🪩

React with 🪩 and I'll put you on the list — free entry, but you need to be on it. Bring whoever you want, just tell me how many of you there'll be.

See you in our favourite back alley in Mitte! 🪩""",

"""{name}! September 26, Cookies, Happy Tunes. Silvanowicz takes the opening set, then it's house, disco and funk from me. Doors at 10pm, dancing until we drop 🪩

Send me a 🪩 and you're on the list — free entry, but you need to be on it. Bring anyone you like, just let me know how many.

See you on the dancefloor! 🪩""",

"""Hey {name}, Happy Tunes returns on September 26 at Cookies and you should be there. Silvanowicz opens, then house, disco and funk with Topgun Tunes. From 10pm 🪩

A 🪩 from you and you're on the list — free entry, but you'll want to be on it. Bring whoever you want, just tell me how many of you there'll be.

See you at Cookies! 🪩""",

"""{name}, save the date: September 26, Happy Tunes at Cookies. Opening set from Silvanowicz, then house, disco and funk with Topgun Tunes. We start at 10pm 🪩

React with 🪩 and you're on the list — free entry, but you need to be on it. Bring whoever you like, just tell me how many.

See you in that back alley in Mitte! 🪩""",

"""Hey {name}! September 26 belongs to Happy Tunes — Cookies, as always. Silvanowicz handles the opening, then house, disco and funk from Topgun Tunes. From 10pm 🪩

Send a 🪩 and I'll add you to the list — free entry, but you need to be on it. And do bring people, just tell me how many of you there'll be.

See you on the dancefloor! 🪩""",

"""{name}! We're doing Happy Tunes again on September 26 at Cookies. Silvanowicz opens, then house, disco and funk with me. Starts at 10pm, ends whenever 🪩

One 🪩 and you're on the list — free entry, but you need to be on it. Bring whoever you want, just tell me how many.

See you Saturday at Cookies! 🪩""",

"""Hey {name}, it's that time again: Happy Tunes on September 26 at Cookies. Silvanowicz plays the opening set, then house, disco and funk with Topgun Tunes. From 10pm we dance for as long as we can 🪩

React with 🪩 and I'll put you on the list — free entry, but you'll want to be on it. Bring anyone you'd like, just let me know how many of you there'll be.

See you in our favourite back alley! 🪩""",

"""{name}, September 26, Cookies, Happy Tunes — would be great to see you! Silvanowicz opens, then house, disco and funk from me. From 10pm 🪩

Send me a 🪩 for the list — free entry, but you need to be on it. Bring whoever you want, just tell me how many of you there'll be.

See you on the dancefloor! 🪩""",

"""Hey {name}! Happy Tunes is back — September 26 at Cookies. Silvanowicz takes the opening, then house, disco and funk with Topgun Tunes. We kick off at 10pm 🪩

A 🪩 from you and you're on the list — free entry, but you need to be on it. And bring whoever you want there, tell me how many of you.

See you at Cookies on the 26th! 🪩""",

"""{name}! Happy Tunes lands at Cookies on September 26 and I'd love you there. Silvanowicz opens, then I take over with house, disco and funk. From 10pm, for as long as we can 🪩

React with 🪩 for the list — free entry, but you need to be on it. Bring whoever you like, just tell me how many.

See you in that alley off Behrenstraße! 🪩""",
]

# --- message 2: the forwardable block (carries the link) ---------------------
# Sent right after the invite. Self-contained, no "hey you" -- so it reads
# correctly to whoever it gets forwarded to.

FORWARD = {
"DE": IG_LINK + """

🪩 HAPPY TUNES — Sa 26.09., ab 22 Uhr
Cookies Bar, Behrenstraße 55, Berlin-Mitte
House, Disco & Funk mit Topgun Tunes, Opening: Silvanowicz
Eintritt frei, aber nur mit Anmeldung.

👉 AUF DIE GÄSTELISTE: Schreib Ben direkt, Name + 🪩 genügt:
""" + WA_LINK + """

(Diese Einladung darfst du gern weiterleiten.)""",

"EN": IG_LINK + """

🪩 HAPPY TUNES — Sat 26 Sept, from 10pm
Cookies Bar, Behrenstraße 55, Berlin-Mitte
House, disco & funk with Topgun Tunes, opening set: Silvanowicz
Free entry, but you need to be on the list.

👉 GET ON THE GUEST LIST: message Ben directly, name + 🪩 is enough:
""" + WA_LINK + """

(Feel free to forward this invite.)""",
}
