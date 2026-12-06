"""How the US was made: the storyboard. Camera keys + every element of every beat, pinned to places or the safe area.

Beats (see story.json): 0 hook - 13 colonies, far landlord | 1 tax on tax | 2 Boston, 342 chests | 3 tea party review
| 4 the breakup letter | 5 eight years of war | 6 they won, the rest is history.
Values wrapped in pick(wide, tall, square) are the only places the composition changes between 16:9, 9:16/4:5 and 1:1.
"""
from engine import *
import figures as fg

LON_ = (-0.13, 51.5); BOSLL = (-71.06, 42.36); PHL_ = (-75.16, 39.95)


def build():
    piece("king_m", fg.king("smug"), 0.36, seed=12); piece("king_sad_m", fg.king("sad"), 0.36, seed=13)
    piece("chest_m", fg.tea_chest(), 0.3, seed=14); piece("fish_m", fg.fish(), 0.55, seed=15)
    piece("decl_m", fg.declaration(), 0.3, paper=True, seed=16); piece("decl_xs", fg.declaration(), 0.2, paper=True, seed=17)
    piece("quill_m", fg.quill(), 0.45, seed=18); piece("drum_m", fg.drum(), 0.5, seed=19)

    # ---- camera. A wide frame pulls out to show London and the colonies together. A narrow frame (9:16, 4:5, 1:1)
    # can't fit both, so it has its own plan: it flies between them, riding along with whatever crosses the ocean.
    if SHAPE == "wide":
        COL = view(-75.0, 39.4, 0.66); WIDE = view(-40.0, 42.0, 0.322); BOS = view(-67.2, 42.2, 1.35)
        PHL = view(-72.6, 40.0, 1.15); COL2 = view(-75.5, 39.6, 0.72)
        camera([(0, (COL[0], COL[1], 0.6)), (cue(0, "long", -4), COL), (cue(0, "landlord", 10), WIDE), (STARTS[2] + 2, WIDE),
                (STARTS[2] + 22, BOS), (STARTS[4] - 2, (BOS[0], BOS[1], 1.5)), (STARTS[4] + 16, PHL), (cue(4, "mailed", -2), PHL),
                (cue(4, "mailed", 26), WIDE), (STARTS[5] + 1, WIDE), (STARTS[5] + 18, COL2), (cue(6, "won", -4), COL2),
                (cue(6, "won", 22), WIDE), (DUR, (WIDE[0], WIDE[1], 0.335))])
    else:
        COL = view(-75.5, pick(0, 39.5, 39.0), pick(0, 0.72, 0.5)); LON = view(pick(0, -4.0, -7.0), pick(0, 50.0, 49.2), pick(0, 1.0, 0.66))
        BOS = view(-69.6, 41.4, pick(0, 1.25, 1.1)); PHL = view(-74.0, 40.6, 1.0); END = view(-73.5, 39.5, pick(0, 0.74, 0.52))
        dcl = cue(4, "declaration", -2); con = cue(6, "constitution", 0)
        camera([(0, (COL[0], COL[1], COL[2] * 0.94)), (cue(0, "long", -4), COL), (cue(0, "landlord", 4), COL), (cue(0, "king", -6), LON),
                (cue(1, "came", 6), LON), (cue(1, "tea", -4), BOS), (STARTS[4] - 2, (BOS[0], BOS[1], BOS[2] * 1.1)),
                (STARTS[4] + 16, PHL), (cue(4, "mailed", 0), PHL), (dcl, LON), (STARTS[5] + 1, LON), (STARTS[5] + 18, COL),
                (cue(6, "won", 18), COL), (cue(6, "won", 30), LON), (con + 2, LON), (con + 16, END), (DUR, (END[0], END[1], END[2] * 0.96))])
    paint_region(cue(0, "colonies", -4), dur=16, sweep="north")

    els = []
    # ---- beat 0: 13 colonies, one landlord far away
    e1 = STARTS[1]
    els += card(0, [("13 colonies,", cue(0, "thirteen", -6)), ("1 landlord:", cue(0, "landlord", -8)), ("the King.", cue(0, "king", -4))], e1)
    els += [
        E("ink", cue(0, "long", 0), pts=[(X0 + 20, Y0 + 210), (X0 + 250, Y0 + 205), (X0 + 420, Y0 + 212)], w=30, color=YEL, style="highlight", dur=10, until=e1),
        E("ransom", cue(0, "thirteen", -2), ll=(-78.6, 38.6), dx=pick(0, 60), dy=pick(0, 160), text="13", size=120, seed=5, every=4, until=cue(0, "long", -2)),
        E("ink", cue(0, "long", 10), path=[(-5.0, 51.0), (-22, 55.5), (-48, 51.5), (-70.4, 42.6)], dashed=True, w=5, dur=22, arrow=True, until=e1),
        E("fig", cue(0, "landlord", 4), ll=pick((-36, 54.2), (-9.5, 54.0), (-15, 50.0)), text="3,000+ MILES", size=26, until=e1),
        E("piece", cue(0, "king", -4), name="king_m", ll=LON_, dx=60, dy=-30, until=STARTS[2]),
        E("ink", cue(0, "britain", -2), circle=LON_, dx=60, dy=-128, r=(78, 52), seed=3, w=5, dur=10, until=e1),
        E("note", cue(0, "britain", 6), ll=LON_, dx=pick(-400, -300), dy=pick(70, 140), text="rent's due.", size=64, ang=3, until=e1 + 10),
    ]
    # ---- beat 1: tax on tax on tax, then the tea
    e2 = STARTS[2]
    els += card(1, [("Tax on", STARTS[1] + 6), ("tax on tax.", cue(1, "taxing", -4))], e2)
    tea_path = [(-6.5, 51.6), (-24, 56.5), (-50, 49.5), (-70.3, 42.5)]
    els += [
        E("ink", cue(1, "kept", -2), path=[(-7.5, 49.2), (-28, 41.0), (-55, 33.5), (-78.8, 32.7)], arrow=True, w=5, dur=14, until=e2),
        E("fig", cue(1, "kept", 4), ll=pick((-40, 36.6), (-9.5, 46.6)), text="SUGAR ACT 1764", size=24, until=e2),
        E("ink", cue(1, "taxing", 0), path=[(-7.5, 50.4), (-28, 46.5), (-55, 41.8), (-73.4, 40.5)], arrow=True, w=5, dur=14, until=e2),
        E("fig", cue(1, "taxing", 6), ll=pick((-40, 45.6), (-9.5, 48.7)), text="STAMP ACT 1765", size=24, until=e2),
        E("ink", cue(1, "came", -4), path=tea_path, arrow=True, w=6, dur=14, until=e2),
        E("fig", pick(cue(1, "came", 2), cue(1, "tea", -2)), ll=pick((-38, 55.8), (-66.0, 43.6)), text="TEA ACT 1773", size=24, until=e2),
        E("mover", cue(1, "came", 0), end=cue(1, "tea", -2), name="chest_m", path=tea_path, until=cue(1, "tea", -2)),
        E("piece", cue(1, "tea", -2), name="chest_m", ll=(-70.3, 42.5), dx=40, dy=-20, until=e2),
        E("ink", cue(1, "tea", 0), circle=BOSLL, r=(70, 52), seed=7, w=6, dur=10, until=e2),
        E("note", cue(1, "tea", 2), ll=BOSLL, dx=40, dy=150, text="not the\ntea!!", size=70, ang=-4, until=e2 + 10),
        E("piece", STARTS[1], name="king_m", ll=LON_, dx=60, dy=-30, slap=False, until=e2),
    ]
    # ---- beat 2: Boston, 342 chests into the harbour
    e3 = STARTS[3]; s3 = STARTS[2]
    els += card(2, [("Boston,", s3 + 8), ("Dec. 16, 1773.", cue(2, "1773", -4))], e3)
    drops = [(150, -60), (250, 40), (360, -40), (200, 150), (330, 160), (450, 70)]
    for i, (dx, dy) in enumerate(drops):
        dx, dy = pick((dx, dy), (dx * 0.55 + 40, dy + 120))
        at = cue(2, "dumped", -2 + i * 4)
        els += [E("piece", at, name="chest_m", ll=BOSLL, dx=dx, dy=dy, ang=(i * 37) % 30 - 15, until=STARTS[4]),
                E("ink", at + 2, ll=BOSLL, splash=True, dx=dx, dy=dy + 40, w=4, dur=6, until=STARTS[4], silent=True)]
    num = pick((860, -170), (260, 420), (330, 360))
    els += [
        E("ransom", cue(2, "342", -3), ll=BOSLL, dx=num[0], dy=num[1], text="342", size=170, seed=4, every=4, until=e3),
        E("title", cue(2, "chests", -2), ll=BOSLL, dx=num[0], dy=num[1] + 120, text="CHESTS OF TEA", size=34, font="elite", sp=4, cps=2, anchor="mt", until=e3),
        E("note", cue(2, "harbor", 0), ll=BOSLL, dx=pick(520, 200), dy=pick(230, -150), text="splash!", size=80, ang=-6, until=e3),
        E("fig", s3 + 6, ll=BOSLL, dx=pick(0, 0, -120), dy=pick(-70, -70, 40), text="BOSTON", size=24, until=STARTS[4]),
    ]
    # ---- beat 3: tea party review
    e4 = STARTS[4]
    fish = pick((760, -60), (260, 330), (300, 200))
    els += card(3, [("Tea party", e3 + 4), ("review:", cue(3, "worst", -2))], e4, h=340, note=("0/10", cue(3, "ever", -4)))
    els += [
        E("piece", cue(3, "fish", -4), name="fish_m", ll=BOSLL, dx=fish[0], dy=fish[1], ang=4, until=e4),
        E("note", cue(3, "fish", 4), ll=BOSLL, dx=fish[0] - 110, dy=fish[1] + 210, text="fish: 10/10", size=70, ang=3, until=e4),
        E("ink", cue(3, "great", -2), circle=BOSLL, dx=fish[0] - 110, dy=fish[1], r=(90, 80), seed=9, w=6, dur=10, until=e4),
    ]
    # ---- beat 4: the breakup letter, mailed across the ocean
    e5 = STARTS[5]; s5 = STARTS[4]; mailed = cue(4, "mailed", 0)
    letter_path = [PHL_, (-50, 48.5), (-24, 53.5), (-1.5, 51.7)]
    els += card(4, [("The breakup", s5 + 10), ("letter.", cue(4, "letter", -2))], e5)
    els += [
        E("ink", s5 + 6, circle=PHL_, r=(46, 36), seed=11, w=5, dur=10, until=mailed),
        E("fig", cue(4, "1776", -4), ll=PHL_, dx=pick(40, 0), dy=60, text="PHILADELPHIA, JULY 4, 1776", size=26, until=mailed + 10),
        E("piece", cue(4, "1776", 6), name="decl_m", ll=PHL_, dx=pick(260, 160), dy=pick(-120, 260), ang=4, until=mailed + 2),
        E("mover", mailed + 2, end=cue(4, "declaration", -2), name="decl_xs", path=letter_path, until=cue(4, "declaration", -2)),
        E("ink", mailed + 4, path=letter_path, dashed=True, w=4, dur=cue(4, "declaration", -2) - mailed - 4, until=e5),
        E("piece", mailed + 6, name="king_m", ll=LON_, dx=60, dy=-30, until=e5),
        E("piece", cue(4, "declaration", -2), name="decl_xs", ll=LON_, dx=-60, dy=60, ang=-8, until=e5),
        E("note", cue(4, "called", -2), ll=pick((-44, 46.0), (-6.0, 50.5)), dx=pick(0, -330), dy=pick(0, 260), text="it's not me,\nit's you.", size=66, ang=-3, until=e5),
        E("fig", cue(4, "independence", -4), ll=LON_, dx=pick(-115, -150), dy=200, text="DECLARATION OF INDEPENDENCE", size=22, until=e5),
    ]
    # ---- beat 5: he took it badly - 8 years of war
    e6 = STARTS[6]; s6 = STARTS[5]
    els += card(5, [("1775-1783:", s6 + 6), ("8 years of war.", cue(5, "eight", -4))], e6, h=340, note=("badly.", cue(5, "badly", -2)))
    for (name, ll, at, dx, dy) in [("LEXINGTON 1775", (-71.3, 42.45), cue(5, "took", -2), pick(36, -60), pick(-12, 34)),
                                    ("SARATOGA 1777", (-73.6, 43.0), cue(5, "badly", 0), pick(-250, -250, 36), pick(-62, -62, -40)),
                                    ("YORKTOWN 1781", (-76.5, 37.24), cue(5, "eight", 2), 36, -12)]:
        els += [E("ink", at, cross=ll, r=20, w=7, dur=6, until=e6),
                E("title", at + 4, ll=ll, dx=dx, dy=dy, text=name, size=26, font="elite", sp=2, cps=2, until=e6)]
    els += [E("piece", s6 + 10, name="drum_m", x=ui(1, 1, -110)[0], y=ui(1, 1, 0, -90)[1], ang=-8, until=e6)]
    # ---- beat 6: they won, new rulebook, the rest is history
    won = cue(6, "won", 0)
    end_sheet = pick(ui(0.5, 1, 60, -185), ui(0.5, 1, 0, -170))
    els += card(6, [("They won.", won - 2), ("New rulebook.", cue(6, "rulebook", -4))], DUR + 1)
    els += [
        E("ransom", pick(won + 14, won + 2), ll=pick((-63.5, 40.6), (-78.5, 41.5)), text="U.S.A.", size=64, seed=7, every=3),
        E("piece", won + 22, name="king_sad_m", ll=LON_, dx=60, dy=-30),
        E("note", cue(6, "rulebook", -2), ll=LON_, dx=pick(-420, -300), dy=pick(60, 100), text="still salty.", size=58, ang=-4),
        E("ink", cue(6, "rulebook", 10), path=[(-12, 49.0), (-6.0, 49.3), (-2.0, 50.2)], w=4, dur=8, arrow=True, head=20),
        E("fig", cue(6, "constitution", -4), ll=PHL_, dx=170, dy=120, text="1787: CONSTITUTION", size=22),
        E("piece", cue(6, "constitution", 0), name="quill_m", ll=PHL_, dx=230, dy=190, ang=-15),
        E("sheet", cue(6, "rest", -10), x=end_sheet[0], y=end_sheet[1], w=pick(900, 860), h=300, seed=90, ang=0.8),
        E("title", cue(6, "rest", -6), x=end_sheet[0] - 370, y=end_sheet[1] - 110, text="THE REST IS", size=80, font="serifb", cps=1.4),
        E("ransom", cue(6, "history", -2), x=end_sheet[0], y=end_sheet[1] + 45, text="HISTORY.", size=86, seed=6, every=3),
        E("ink", cue(6, "history", 16), pts=[(end_sheet[0] - 320, end_sheet[1] + 115), (end_sheet[0], end_sheet[1] + 109), (end_sheet[0] + 320, end_sheet[1] + 117)],
          w=26, color=YEL, style="highlight", dur=10),
    ]
    return els
