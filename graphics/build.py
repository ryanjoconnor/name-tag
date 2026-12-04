"""Name Tag README graphics."""
import pathlib
import sys
from kit import *  # noqa: F403

OUT = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "assets")
CARD = TONE_RED  # the site's Name Tag card

# Invented person. Addresses are masked on purpose: every plausible Gmail
# address belongs to somebody.
PERSONAL = "jordan.e••••@gmail.com"
FIELDS = [
    ("Employer", "Northwind Health"),
    ("Job title", "VP, People Operations"),
    ("Work email", "j.ellis@northwind••••.com"),
    ("LinkedIn", "linkedin.com/in/jordan-e••••"),
]


def hero():
    css = (
        ".row{opacity:0;animation:rise .7s cubic-bezier(.16,1,.3,1) forwards}"
        ".r1{animation-delay:.9s}.r2{animation-delay:1.3s}.r3{animation-delay:1.7s}.r4{animation-delay:2.1s}"
        ".keep{opacity:0;animation:rise .7s cubic-bezier(.16,1,.3,1) 2.7s forwards}"
        "@keyframes rise{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}"
        ".scan{animation:scan 1.1s cubic-bezier(.45,0,.55,1) .2s 1 forwards;opacity:0}"
        "@keyframes scan{0%{opacity:0;transform:translateX(0)}15%{opacity:1}85%{opacity:1}100%{opacity:0;transform:translateX(520px)}}"
    )
    p = PAPER
    x, w = 648, 560
    b = []
    # before: all the form gave us
    b.append(text(x, 92, "WHAT THE FORM GAVE US", size=13.5, weight=700, fill=p, ls=2.2, opacity=.6))
    b.append(f"<rect x='{x}' y='108' width='{w}' height='64' rx='14' fill='{p}' fill-opacity='.09' stroke='{p}' stroke-opacity='.16'/>")
    b.append(f"<circle cx='{x+34}' cy='140' r='17' fill='none' stroke='{p}' stroke-opacity='.45' stroke-width='1.6' stroke-dasharray='3 4'/>")
    b.append(text(x + 34, 146, "?", size=17, weight=600, fill=p, anchor="middle", opacity=.7))
    b.append(text(x + 66, 146.5, PERSONAL, size=19, weight=500, fill=p, opacity=.95))
    b.append(text(x + w - 22, 146.5, "no company, no title", size=15, weight=500, fill=p, opacity=.5, anchor="end"))
    b.append(f"<g class='scan anim'><rect x='{x+4}' y='112' width='36' height='56' rx='10' fill='{p}' fill-opacity='.22'/></g>")
    # the lookup
    b.append(f"<line x1='{x+34}' y1='176' x2='{x+34}' y2='222' stroke='{p}' stroke-opacity='.35' stroke-width='1.6' stroke-dasharray='3 5'/>")
    b.append(f"<polygon points='{x+34},230 {x+28},220 {x+40},220' fill='{p}' fill-opacity='.55'/>")
    b.append(text(x + 58, 206, "Looked up in Clay, 20 minutes before Front Desk replies", size=15, weight=500, fill=p, opacity=.72))
    # after: the HubSpot contact
    cy, ch = 240, 288
    b.append(f"<rect x='{x}' y='{cy}' width='{w}' height='{ch}' rx='18' fill='{p}'/>")
    b.append(f"<circle cx='{x+40}' cy='{cy+42}' r='18' fill='{INK}'/>")
    b.append(text(x + 40, cy + 48, "JE", size=13, weight=700, fill=p, anchor="middle", ls=.6))
    b.append(text(x + 72, cy + 38, "Jordan Ellis", size=21, weight=600, fill=INK, ls=-.2))
    b.append(text(x + 72, cy + 61, "HubSpot contact, after Name Tag", size=14.5, weight=500, fill=MUTED))
    b.append(f"<line x1='{x+24}' y1='{cy+84}' x2='{x+w-24}' y2='{cy+84}' stroke='{INK}' stroke-opacity='.10'/>")
    # the check that makes the rest safe
    b.append(f"<g class='keep anim'><rect x='{x+w-196}' y='{cy+26}' width='172' height='30' rx='15' fill='{FOREST}' fill-opacity='.10'/>")
    b.append(check_icon(x + w - 176, cy + 41, 8, ring=FOREST, tick=PAPER))
    b.append(text(x + w - 160, cy + 46, "NAME CHECK PASSED", size=11.5, weight=700, fill=FOREST, ls=1.2) + "</g>")
    for i, (k, v) in enumerate(FIELDS):
        yy = cy + 116 + i * 34
        b.append(f"<g class='row r{i+1} anim'>")
        b.append(f"<circle cx='{x+30}' cy='{yy-5}' r='4' fill='{CARD}'/>")
        b.append(text(x + 46, yy, k, size=15, weight=600, fill=MUTED))
        b.append(text(x + 172, yy, v, size=17, weight=500, fill=INK))
        b.append("</g>")
    b.append(f"<g class='keep anim'><rect x='{x+24}' y='{cy+ch-48}' width='{w-48}' height='32' rx='16' fill='{CARD}' fill-opacity='.10'/>")
    b.append(text(x + 44, cy + ch - 27, "PRIMARY EMAIL KEPT", size=12, weight=700, fill=CARD, ls=1.4))
    b.append(text(x + 196, cy + ch - 27, PERSONAL + ", as they wrote in", size=14, weight=500, fill="#5a2a1f") + "</g>")
    return agent_hero(card=CARD, eyebrow_fill=PAPER, label="CONTACTS", name="Name Tag",
                      subtitle=["Turns a personal email address", "into a professional profile."], numeral="02",
                      right="\n".join(b), css=css,
                      title="Name Tag: turns a personal email address into a professional profile.",
                      desc="A contact who wrote in from a personal Gmail address, with no company or title, is looked up in Clay; the HubSpot contact then shows an employer, a job title, a work email and a LinkedIn profile, and the personal address stays primary.")



def stats(theme):
    return stat_strip(theme, [
        ("8", None, ["runs a day, each 20", "minutes before Front Desk"]),
        ("185", None, ["contacts handled", "since 3 October"]),
        ("68", "%", ["matched to a person,", "after the name check"]),
        ("51", None, ["employer companies", "created and linked"]),
        ("82", None, ["tests, run offline", "in a fraction of a second"]),
    ], title="Name Tag at a glance",
        desc="8 runs a day, each 20 minutes before Front Desk. 185 contacts handled since 3 October 2026. 68% matched to a person after the name check. 51 employer companies created and linked. 82 tests, run offline.")


def band(x0, y0a, y0b, x1, y1a, y1b):
    xm = (x0 + x1) / 2
    return (f"M{x0} {y0a:.1f} C{xm} {y0a:.1f} {xm} {y1a:.1f} {x1} {y1a:.1f} "
            f"L{x1} {y1b:.1f} C{xm} {y1b:.1f} {xm} {y0b:.1f} {x0} {y0b:.1f} Z")


def outcomes(theme):
    """Where every contact went, from the live ledger's counts (3 Oct to 4 Dec 2026)."""
    t = THEMES[theme]
    W, H = 1200, 740
    S = 1.5                       # pixels per contact
    bw = 14                       # node bar width
    x0, x1, x2 = 250, 560, 840
    total, found, nomatch, err = 185, 129, 53, 3
    written, linked, withheld = 118, 6, 5
    h = lambda n: max(n * S, 5)
    # column 1
    g1 = 26
    c1_total = h(found) + h(nomatch) + h(err) + 2 * g1
    c1_top = 232
    f_top = c1_top; f_bot = f_top + h(found)
    n_top = f_bot + g1; n_bot = n_top + h(nomatch)
    e_top = n_bot + g1; e_bot = e_top + h(err)
    # column 0, centred on column 1
    c0_top = c1_top + (c1_total - h(total)) / 2; c0_bot = c0_top + h(total)
    # column 2, centred on "found"
    g2 = 22
    c2_total = h(written) + h(linked) + h(withheld) + 2 * g2
    w_top = f_top + (h(found) - c2_total) / 2; w_bot = w_top + h(written)
    l_top = w_bot + g2; l_bot = l_top + h(linked)
    x_top = l_bot + g2; x_bot = x_top + h(withheld)
    ink = t["ink"]
    good = RED
    css = ("@keyframes reveal{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}"
           ".flows{animation:reveal 1.6s cubic-bezier(.16,1,.3,1) .2s both}")
    b = []
    b.append(text(64, 64, "WHAT HAPPENED TO EVERY CONTACT", size=15, weight=700, fill=RED, ls=2.4))
    b.append(f"<text x='62' y='114' font-size='38' font-weight='600' fill='{ink}' letter-spacing='-1'>185 personal addresses in."
             f"<tspan fill='{t['muted']}'> 124 professional profiles out.</tspan></text>")
    # flows
    fl = ["<g class='flows anim'>"]
    s0 = c0_top
    for (top, bot, n, col, op) in [(f_top, f_bot, found, good, .30), (n_top, n_bot, nomatch, ink, .10), (e_top, e_bot, err, ink, .10)]:
        fl.append(f"<path d='{band(x0 + bw, s0, s0 + h(n) if n > 3 else s0 + n * S, x1, top, bot)}' fill='{col}' fill-opacity='{op}'/>")
        s0 += n * S
    s1 = f_top
    for (top, bot, n, col, op) in [(w_top, w_bot, written, good, .42), (l_top, l_bot, linked, good, .42), (x_top, x_bot, withheld, ink, .16)]:
        fl.append(f"<path d='{band(x1 + bw, s1, s1 + n * S, x2, top, bot)}' fill='{col}' fill-opacity='{op}'/>")
        s1 += n * S
    fl.append("</g>")
    b += fl
    # nodes
    def node(x, top, bot, col):
        return f"<rect x='{x}' y='{top:.1f}' width='{bw}' height='{bot-top:.1f}' rx='3' fill='{col}'/>"
    b.append(node(x0, c0_top, c0_bot, ink))
    b.append(node(x1, f_top, f_bot, good))
    b.append(node(x1, n_top, n_bot, ink))
    b.append(node(x1, e_top, e_bot, ink))
    b.append(node(x2, w_top, w_bot, good))
    b.append(node(x2, l_top, l_bot, good))
    b.append(node(x2, x_top, x_bot, ink))
    # labels
    def label(x, y, big, rows, anchor="start", col=None):
        out = [text(x, y, big, size=40, weight=600, fill=col or ink, ls=-1.2, anchor=anchor)]
        out.append(lines(x, y + 31, rows, size=16.5, lh=22, weight=500, fill=t["muted"], anchor=anchor))
        return "\n".join(out)
    mid0 = (c0_top + c0_bot) / 2
    b.append(label(x0 - 18, mid0 - 16, "185", ["personal addresses", "sent to Clay"], anchor="end"))
    b.append(text(x1 + bw, f_top - 18, "129", size=40, weight=600, fill=ink, ls=-1.2, anchor="end"))
    b.append(text(x1 - 66, f_top - 18, "Clay found a profile", size=16.5, weight=500, fill=t["muted"], anchor="end"))
    b.append(label(x1 + bw + 18, n_top + 34, "53", ["no match: marked as", "looked, nothing found"]))
    b.append(text(x1 + bw + 18, e_top + 8, "3 Clay errors, retried later", size=16.5, weight=500, fill=t["muted"]))
    b.append(label(x2 + bw + 18, w_top + 52, "118", ["profiles written,", "empty fields only"], col=good))
    b.append(text(x2 + bw + 18, (l_top + l_bot) / 2 + 6, "6 also linked to their work record", size=16.5, weight=500, fill=ink))
    b.append(text(x2 + bw + 18, (x_top + x_bot) / 2 + 6, "5 withheld: Clay named someone else", size=16.5, weight=500, fill=ink))
    # what the profiles added
    py = 620
    b.append(f"<line x1='64' y1='{py-44}' x2='{W-64}' y2='{py-44}' stroke='{ink}' stroke-opacity='.12'/>")
    b.append(text(64, py - 12, "WHAT THE 124 PROFILES ADDED", size=13.5, weight=700, fill=t["muted"], ls=2))
    fills = [("LinkedIn", 124), ("Country", 121), ("Company", 97), ("Job title", 95), ("Work email", 68)]
    cw, gap = 196, 22
    for i, (k, n) in enumerate(fills):
        x = 64 + i * (cw + gap)
        pct = round(n / 124 * 100)
        b.append(text(x, py + 30, k, size=17, weight=600, fill=ink))
        b.append(text(x + cw, py + 30, f"{pct}%", size=17, weight=600, fill=t["muted"], anchor="end"))
        b.append(f"<rect x='{x}' y='{py+44}' width='{cw}' height='8' rx='4' fill='{ink}' fill-opacity='.08'/>")
        b.append(f"<rect x='{x}' y='{py+44}' width='{cw * n / 124:.1f}' height='8' rx='4' fill='{good}' fill-opacity='{.9 if i == 0 else .75}'/>")
    b.append(text(64, H - 22, "Live record, 3 October to 4 December 2026. Counts only: no contact is shown. Fields are written only where the record was empty.",
                  size=15, weight=500, fill=t["muted"]))
    return svg(W, H, "\n".join(b), css=css + REDUCED_MOTION,
               title="What happened to every contact Name Tag handled",
               desc="185 personal addresses were sent to Clay. Clay found a profile for 129, no match for 53, and failed on 3, which are retried. Of the 129, 118 profiles were written to empty fields only, 6 were written and linked to the person's work record, and 5 were withheld because Clay named someone else. Across the 124 profiles: LinkedIn 100%, country 98%, company 78%, job title 77%, work email 55%.")


def linked(theme):
    t = THEMES[theme]
    W, H = 1200, 560
    ink = t["ink"]
    panel = PAPER if theme == "light" else "#161616"
    card = t["panel"] if theme == "light" else "#222221"
    b = [f"<rect width='{W}' height='{H}' rx='24' fill='{panel}'/>",
         f"<rect x='.5' y='.5' width='{W-1}' height='{H-1}' rx='24' fill='none' stroke='{ink}' stroke-opacity='.08'/>"]
    b.append(text(64, 76, "ONE PERSON, TWO RECORDS", size=15, weight=700, fill=RED, ls=2.4))
    b.append(text(62, 128, "Linked, never merged.", size=38, weight=600, fill=ink, ls=-1))
    # left: what Name Tag does
    b.append(text(64, 184, "WHAT NAME TAG DOES", size=13.5, weight=700, fill=t["muted"], ls=2))
    def rec(x, y, w, kind, addr, rows):
        out = [f"<rect x='{x}' y='{y}' width='{w}' height='196' rx='16' fill='{card}' stroke='{ink}' stroke-opacity='.10'/>",
               text(x + 22, y + 34, kind, size=13, weight=700, fill=t["muted"], ls=1.6),
               f"<circle cx='{x+38}' cy='{y+72}' r='16' fill='{INK if theme == 'light' else PAPER}'/>",
               text(x + 38, y + 77.5, "JE", size=12, weight=700, fill=PAPER if theme == "light" else INK, anchor="middle", ls=.5),
               text(x + 66, y + 68, "Jordan Ellis", size=19, weight=600, fill=ink),
               text(x + 66, y + 89, addr, size=14.5, weight=500, fill=t["soft"])]
        for i, r in enumerate(rows):
            yy = y + 130 + i * 26
            out.append(f"<circle cx='{x+26}' cy='{yy-5}' r='3' fill='{ink}' fill-opacity='.45'/>")
            out.append(text(x + 38, yy, r, size=15, weight=500, fill=t["soft"]))
        return "\n".join(out)
    b.append(rec(64, 206, 252, "PERSONAL RECORD", "jordan.e••••@gmail.com",
                 ["Webinar signup", "Newsletter", "Its own emails"]))
    b.append(rec(424, 206, 252, "WORK RECORD", "j.ellis@northwind••••.com",
                 ["Team deal", "Cohort seat", "Its own emails"]))
    # the link
    b.append(f"<line x1='316' y1='304' x2='424' y2='304' stroke='{RED}' stroke-width='2.5'/>")
    b.append(f"<rect x='322' y='288' width='96' height='32' rx='16' fill='{RED}'/>")
    b.append(text(370, 309, "SAME PERSON", size=10.5, weight=700, fill=PAPER, anchor="middle", ls=1))
    b.append(lines(64, 448, ["Each record keeps its own address, deals, enrollments and lists.",
                             "The link tells a person, and Front Desk, that they are one human."],
                   size=16, lh=24, weight=500, fill=t["soft"]))
    # right: what it refuses to do
    rx = 748
    b.append(f"<line x1='{rx-36}' y1='170' x2='{rx-36}' y2='{H-60}' stroke='{ink}' stroke-opacity='.10'/>")
    b.append(text(rx, 184, "WHAT IT REFUSES TO DO: MERGE", size=13.5, weight=700, fill=t["muted"], ls=2))
    b.append(f"<rect x='{rx}' y='206' width='388' height='100' rx='16' fill='none' stroke='{ink}' stroke-opacity='.25' stroke-dasharray='5 5'/>")
    b.append(text(rx + 24, 246, "One record, one send address", size=19, weight=600, fill=ink, opacity=.55))
    b.append(text(rx + 24, 274, "the other relationship's emails stop", size=15, weight=500, fill=t["muted"]))
    b.append(f"<path d='M{rx+340} 236 l24 24 M{rx+364} 236 l-24 24' stroke='{RED}' stroke-width='3' stroke-linecap='round'/>")
    for i, r in enumerate(["Deals and enrollments move to the survivor",
                           "Cohort emails can fire a second time",
                           "It cannot be undone, and the record gets a new id"]):
        yy = 352 + i * 34
        b.append(f"<path d='M{rx+2} {yy-11} l10 10 M{rx+12} {yy-11} l-10 10' stroke='{RED}' stroke-width='2.2' stroke-linecap='round'/>")
        b.append(text(rx + 26, yy, r, size=16, weight=500, fill=t["soft"]))
    b.append(lines(rx, 470, ["Merges are refused in code. Name Tag links on its", "own only when the two names agree."],
                   size=16, lh=24, weight=500, fill=t["muted"]))
    return svg(W, H, "\n".join(b),
               title="Linked, never merged",
               desc="One person on two records, a personal one and a work one, each with its own address, deals and emails, joined by a Same person link. Name Tag refuses to merge them, because a merge leaves one send address, moves deals and enrollments, can re-send cohort emails, and cannot be undone.")


if __name__ == "__main__":
    write(f"{OUT}/hero.svg", hero())
    for th in ("light", "dark"):
        write(f"{OUT}/stats-{th}.svg", stats(th))
        write(f"{OUT}/outcomes-{th}.svg", outcomes(th))
        write(f"{OUT}/linked-{th}.svg", linked(th))
    print("wrote", OUT)
