"""gfx_screens.py: whole screens drawn by tile maps (rows G02-G24 of docs/re/graphics.md), on gfx.Screens canvases."""
import gfx
import gfx_story
TRIAL, TRIAL_RESULT, TRIAL_HELP = 0x0E8C63, 0x0EB96C, 0x0EBF31
BET, BET_TABLE = 0x0E0000, 0x0EF86A  # and two maps that lie unpacked in the ROM:
ODDS, GRID = 0x03BE47, 0x03C647
MENU, TALLY = 0x0A66AA, 0x0EFE14
PORTRAITS, RACE, SIGN = 0x0B332E, 0x020000, 0xC100 // 32
CARDS, FACES, CRASH = 0x0A0000, 0x0C6F1A, 0x0CCCB3
GO_SPRITE = 0x09B29C  # sprite list of ゴォ〜 (x, y, tile, attributes, size), its ォ
MANGA, MANGA_MAP = 0x0E5057, 0x0EEB22
STAFF, STAFF_MAP, ENDS, FREE = 0x03EE38, 0x0EF00B, 0x09FAFF, 0x09C240  # FREE: where the Japanese strings were
STAFF_LINES = (  # map row, then a centred line or (x, align, text)s
    (0, "EXECUTIVE PRODUCER"), (3, "Takayuki Kamikura"), (5, "SUPERVISOR & PRODUCER"), (8, "Shoichi Iida"),
    (10, "SUPERVISOR"), (13, "Seiji Tashiro"), (15, "MARKETING DIRECTOR"), (18, "Shuhei Iida"), (21, "MARKETING"),
    (24, "Hideyuki Kashimura"), (26, "DIRECTOR"), (29, "Masahiro Uramoto"), (32, "PUBLICITY DIRECTOR"),
    (35, "Koichiro Sakurai"), (37, "PRODUCER"), (40, "Ryoji Amano"), (48, "PROGRAMMERS"), (51, "Ryoji Amano"),
    (54, (110, "l", "Tsuyoshi")), (56, "GRAPHICS"), (59, (110, "r", "Ito-chan")),
    (62, (110, "r", "Shiopi"), (146, "l", "Hiro-chan")), (64, "TEST PLAYERS"), (67, "Atsuki Takeda"),
    (70, (116, "r", "Takashi Abe"), (140, "l", "Toshiyuki Hino")), (72, "SPECIAL THANKS"),
    (75, (108, "r", "Atsushi Osuga"), (132, "l", "Takashi Matsuda")),
    (78, (108, "r", "Ichiro Honma"), (132, "l", "Tomo-chan's Papa")))
STAGE, PRAISE =0x0AD42D, (0x09F8FA, 0x09F910, 0x09F926, 0x09F93C)
TIPS, ABSENT = 0x09F27E, 0x09F32F  # label records (1 row, n tiles, tile numbers); 7x2 bytes copied into each empty player box


def bevelled(c, x, y, text, font, ramp, light, dark):
    """Letters shaded row by row like the game's logos, a light edge at the top right and a dark one below."""
    m = gfx.mask(text, font)
    for a, b in m:
        for i, j in gfx.SHADOW:
            if (a + i, b + j) not in m:
                c.px[y + b + j][x + a + i] = dark
    for a, b in m:
        edge = (a + 1, b) not in m or (a, b - 1) not in m
        c.px[y + b][x + a] = light if edge else ramp[b * len(ramp) // (max(k for _, k in m) + 1)]


def trial(block, out):  # うでだめし, on both screens
    screens = gfx.Screens(block(TRIAL), spare=range(0x1D7, 0x200))
    result, guide = screens.canvas(block(TRIAL_RESULT)), screens.canvas(block(TRIAL_HELP))
    for c in (result, guide):
        for rect in ((64, 8, 184, 16), (64, 16, 192, 40)):
            c.fill(rect, 1)
        for x, word in ((64, "SKILL"), (131, "TEST")):
            bevelled(c, x, 11, word, "slogan34", (3, 4, 5, 6, 7, 8, 9, 10, 9, 7, 5, 3, 2, 3, 4, 6, 7, 8), 11, 15)
    for y, word, count in ((56, "DOTS", "DOTS"), (80, "SLIMES", "POINTS"), (104, "TIME", None), (128, "TOTAL", None)):
        paper, ink = (6, 3) if word != "TOTAL" else (7, 11)
        result.fill((16, y, 64, y + 16), paper)
        result.text(39, y + 2, word.title(), ink, "label", align="c")
        if count:
            result.fill((104, y, 136, y + 8), 6)
            result.text(135, y + 2, count, 11, "small", align="r")
        result.fill((120, y + 8, 136, y + 16), 7)
        result.text(135, y + 10, "PTS", 11, "small", align="r")
    for y, word, ink in ((56, "START", 7), (170, "GOAL", 13)):
        guide.fill((222, 55, 241, 97) if ink == 7 else (222, 166, 241, 208), 6)
        for k, letter in enumerate(word):
            guide.text(231, y + k * 8, letter, ink, "bold", edge=15, align="c")
    screens.save()


def bet(block, out):  # the odds page and the grid of bets to its right
    screens = gfx.Screens(block(BET), spare=[
        *range(0x28, 0x30), *range(0x3B, 0x40), *range(0x4B, 0x56), *range(0x60, 0x66), *range(0x70, 0x7B),  # kana
        0x9C, 0xA5, 0xBE, 0xC5, 0xCB, 0xCC, 0xD7, 0xD8, 0xD9, 0xE6, 0xE7, 0xE8, 0xE9, 0xED, 0xEE, 0xEF, 0xF6, 0xFE,  # blank
        *range(0x1EA, 0x1F4), *range(0x1FA, 0x200)])
    at, spots, cells = TIPS, [], [bytearray(b"\x0F\x20" * 64) for _ in range(7)]
    lines = [screens.canvas(b, rows=2, plain=True) for b in cells]
    for c, text in zip(lines, ("WITH ANY", "A SURE BET!", "DREAM BIG", "NO GOOD!", "!!!!!", "MAYBE?")):  # after a number
        assert out[at] == 1 and 1 + c.text(1, 2, text, 15, "bold") <= out[at + 1] * 8, text
        spots.append(range(at + 2, at := at + 2 + out[at + 1]))
    lines[6].text(1, 2, "SITTING", 15, "bold")
    lines[6].text(55, 10, "OUT", 15, "bold", align="r")
    spots.append([ABSENT + y * 7 + x if x < 7 else None for y in (0, 1) for x in range(32)])

    odds = screens.canvas(out, ODDS)
    assert odds.words[15 * 32 + 26] == 0x63  # the ♥ of the START panel
    odds.fill((24, 88, 96, 104), 10)
    x = 29
    for letter, colour in zip("Oyaji's Tips", (9, 5, 7, 1, 7, 5, 13, 0, 9, 5, 7, 13)):
        if letter != " ":
            odds.text(x + (letter == "'"), {"y": 93, "j": 91, "p": 93, "a": 93, "s": 93, "'": 91}.get(letter, 91), letter, colour, edge=15)
        x += round(gfx.face("text").getlength(letter))
    heart = [row[209:216] for row in odds.px[121:128]]
    odds.fill((168, 120, 216, 128), 10)
    odds.fill((209, 104, 224, 112), 10)
    odds.text(169, 121, "TO BEGIN", 15, "start", gap=-1)
    for y, row in enumerate(heart):
        odds.px[121 + y][211:218] = row
    grid = screens.canvas(out, GRID)
    assert 0x78 in grid.tiles
    for i, t in enumerate(grid.tiles):
        if t == 0x78:  # the い of ばい; here it isn't tile 0E
            grid.put(i, grid.tile(0x20 + 4))
    screens.save()

    for places, b in zip(spots, cells):  # these name a tile in one byte
        for i, o in enumerate(places):
            if o is not None:
                assert b[i * 2 + 1] == 0x20
                out[o] = b[i * 2]

    times = gfx.Canvas(block(BET), (0xC, 0xD, 0xE), 3)  # N ばい
    times.fill(None, 10)
    times.text(1, 2, "x", 15, "bold")
    times.save()
    for t, text in ((0x100, "ON FIRE!!"), (0x108, "GOOD FORM"), (0x140, "SO-SO"), (0x148, "OFF FORM"), (0x180, "LONG SHOT"),
                    (0x188, "HOPELESS")):
        c = gfx.Canvas(block(BET), range(t, t + 8), 8)
        c.fill(None, 10)
        c.text(32, 2, text, 15, "bold", align="c")
        c.save()
    c = gfx.Canvas(block(BET), [row + i for row in (0x190, 0x1A0, 0x1B0) for i in range(8)], 8)
    c.fill((50, 3, 62, 22), 15, on={11})  # ボケ〜 beside the LONG SHOT face
    c.fill((57, 15, 58, 16), 15)
    for k, letter in enumerate("DUH"):
        c.text(57, 4 + k * 6, letter, 11, "tiny", edge=15, align="c")
    c.save()


def results(block, out):  # せいせきはっぴょ〜, after the bets and after a battle
    for tiles, cells, y in ((BET, BET_TABLE, 24), (MENU, TALLY, 8)):
        screens = gfx.Screens(block(tiles))
        c = screens.canvas(block(cells))
        c.heal((56, y, 200, y + 16), {1, 2, 3, 8, 9, 10, 11}, "v")
        c.text(128, y, "RESULTS!", 3, "slogan", edge=1, around=gfx.SHADOW, align="c", gap=2)
        screens.save()


def menu(block, out):  # the four buttons: 16x16 sprites, five a row; the sixth (4A, 6A) is every button's right end
    for text, rows in (("BATTLE", ((0x24, 0x26, 0x28, 0x2A, 0x2C), (0x2E, 0x4C, 0x4E, 0x6C, 0x6E))),
                       ("GRAND PRIX", ((0x80, 0x82, 0x84, 0x86, 0x88), (0xA0, 0xA2, 0xA4, 0xA6, 0xA8))),
                       ("SKILL TEST", ((0x8A, 0x8C, 0x8E, 0xC0, 0xC2), (0xAA, 0xAC, 0xAE, 0xE0, 0xE2))),
                       ("OPTIONS", ((0x40, 0x42, 0x44, 0x46, 0x48), (0x60, 0x62, 0x64, 0x66, 0x68)))):
        c = gfx.Canvas(block(MENU), [0x200 + s + low + side for row in rows for low in (0, 16) for s in row for side in (0, 1)], 10)
        for row in c.px:  # shaded top to bottom only
            row[7:] = [row[7]] * (len(row) - 7)
        c.text(43, 9, text, 9, "button", edge=11, align="c")
        for x, y in [(x, y) for x, y in c.spots(None) if x and y and c.px[y][x] == 9 and 11 in (c.px[y - 1][x], c.px[y][x - 1])]:
            c.px[y][x] = 8  # lit from the top left, as the Japanese letters were
        c.save()
    block(MENU)[0xE9 * 32:0xEC * 32] = block(MENU)[0xE6 * 32:0xE9 * 32]  # イマジニア on the roof: the game's own IMAGIN sign


def stage(block, out):  # いろは board, the praise written with its letters, the plaque and the two scrolls of the story stage
    # A-P sit where the game looks for the 16 kana ($93:DE89); the praise needs three more
    corners = dict(zip("ABCDEFGHIJKLMNOPRT!", (0x40, 2, 4, 6, 8, 0xA, 0xC, 0xE, 0x20, 0x22, 0x24, 0x26, 0x28, 0x2A, 0x2C, 0x2E, 0x42, 0x44, 0x46)))
    for letter, t in corners.items():
        c = gfx.Canvas(block(STAGE), (t, t + 1, t + 16, t + 17), 2)
        c.fill(None, 15)
        c.text(8, 2, letter, 11, "label", align="c")  # upright and plain: players copy these codes, I and L must differ
        if letter == "O":  # the font's has uneven corners, which read as a Q
            c.fill((5, 2, 12, 13), 11)
            c.fill((7, 4, 10, 11), 15)
            for x, y in ((5, 2), (11, 2), (5, 12), (11, 12)):
                c.px[y][x] = 15
        c.save()
    for o, word in zip(PRAISE, ("CHAMP", "GREAT", "NICE!", "GOOD")):
        assert out[o:o + 2] == bytes((2, 2 * len(word)))
        out[o + 2:o + 2 + 4 * len(word)] = bytes(corners[x] + low + side for low in (0, 16) for x in word for side in (0, 1))
    c = gfx.Canvas(block(STAGE), range(0xA0, 0xAC), 12)
    c.fill(None, 15)
    c.text(48, 1, "TODAY'S WISDOM", 12, "bold", align="c")
    c.save()
    left = gfx.Canvas(block(STAGE), (0xB1, 0xB2, 0xC1, 0xC2), 2)
    left.fill((6, 0, 16, 16), 15)
    left.text(12, 2, "G", 4, "bold", align="c")
    left.text(12, 9, "O", 4, "bold", align="c")
    left.save()
    right = gfx.Canvas(block(STAGE), (0xB4, 0xB5, 0xC4, 0xC5), 2)
    right.fill(None, 15, on={12, 13, 14})
    right.text(0, 0, "BC", 12, "label", gap=1)
    right.fill((0, 13, 11, 15), 12)
    right.save()


def portraits(block, out):  # 食 behind Tsuyoshi on the character select, both of his poses
    for at, paper in ((0x88, 8), (0x188, 6)):
        c = gfx.Canvas(block(PORTRAITS), [at + row * 16 + x for row in range(8) for x in range(8)], 8)
        gfx_story.wallpaper(c, {5}, {paper})
        c.save()


def day_off(block, out):  # お休み中, the sign of a rider who sits the race out: 19 windows on a scrolling line
    line = gfx.Canvas(bytearray(32), [None] * 24, 12)
    line.fill(None, 1)
    line.text(16, 2, "ON BREAK", 15, "label")
    for i in range(19):
        t = SIGN + i * 4
        c = gfx.Canvas(block(RACE), range(t, t + 4), 2)
        c.px = [row[i * 4 + 3:i * 4 + 19] for row in line.px[:16]]
        c.save()


def intro_cards(block, out):  # the attract mode's big words, black on grey here, white on black on screen
    screens = gfx.Screens(block(CARDS), spare=range(512))
    ink, paper = 1, 4
    for o, lines in ((0x0C9704, (("BATTLE", 40), ("CROSS", 88), ("IS ON!", 136))), (0x0C9893, (("AMBITION", 88),)),
                     (0x0C9961, (("RED HOT", 88),)), (0x0C9A3B, (("BURNING", 88),))):
        c = screens.canvas(block(o), rows=32)
        c.fill(None, paper)
        for text, y in lines:
            c.text(128, y, text, ink, "card", align="c")
    halves = [screens.canvas(block(o), rows=32) for o in (0x0C9BBB, 0x0C9CAF)]  # a line 64 cells long, a spotlight moves along it
    line = gfx.Canvas(bytearray(32), [None] * 64 * 32, 64)
    line.fill(None, paper)
    line.text(208, 80, "SHADY FIGURES", ink, "card", align="c")
    for n, c in enumerate(halves):
        for y, row in enumerate(c.px):
            row[:] = line.px[y][n * 256:n * 256 + 256]
    screens.save()


def intro_noises(block, out):  # ゴォ〜 over the four faces (the 〜 repeats, so it is an O); ひ〜っ and いや〜っ in the crash
    # every other 〜 is shown upside down: its O stands in the middle of the tile, FW on the same line
    for tiles, cols, text, font, x, y in (([0x120 + r * 16 + k for r in range(4) for k in range(4)], 4, "FW", "roar", 17, 14),
                                          ((0x124, 0x125, 0x134, 0x135), 2, "O", "roaring", 8, 1),
                                          ((0x126, 0x127, 0x136, 0x137), 2, "O", "roaring", 7, 1)):
        c = gfx.Canvas(block(FACES), tiles, cols)
        c.fill(None, 0)
        c.text(x, y, text, 15, font, edge=13, align="c")
        c.save()
    assert out[GO_SPRITE:GO_SPRITE + 3] == b"\xDA\xCC\x24"
    out[GO_SPRITE] = 0xE0  # the first O, as far from the row behind it as those are from each other
    for first, n, text in ((0x1A2, 6, "EEEK!"), (0x1A8, 8, "NOOOO!")):
        c = gfx.Canvas(block(CRASH), [first + r * 16 + k for r in range(2) for k in range(n)], n)
        c.fill(None, 0)
        c.text(n * 4, 3, text, 11, "text", align="c", gap=1)
        c.save()


def manga(block, out):  # the five panels under the staff credits
    screens = gfx.Screens(block(MANGA))
    c = screens.canvas(block(MANGA_MAP), rows=32)
    dark, paper = 1, 14

    def column(x, y, step, *words):
        for i, word in enumerate(words):
            c.text(x, y + i * step, word, dark, "tiny", align="c")

    for rect in ((77, 0, 96, 35), (79, 35, 95, 39), (97, 0, 115, 43), (178, 0, 190, 43),  # bubbles
                 (0, 63, 23, 118), (9, 114, 14, 119), (75, 63, 96, 96), (80, 94, 92, 98), (97, 64, 122, 94)):
        c.fill(rect, paper)
    column(85, 5, 10, "HALT", "YOU", "LOT!")  # まてい きさまら
    column(106, 6, 10, "ODD", "GUY", "...")  # 変なヤツ…
    column(182, 6, 10, "WHO", "IS", "HE?")  # 何あいつ…
    # よろこぶのは… ワタシをたおしてからにしろっ!!, right to left: here the left bubble is read first
    column(11, 75, 10, "NOT", "SO", "FAST!")
    column(85, 67, 7, "BEAT", "ME", "FIRST", "!!")
    column(109, 67, 7, "LET'S", "GO!", "LET'S", "GO!")  # 行こう 行こう
    for rect in ((60, 64, 62, 74), (62, 64, 67, 87), (67, 64, 70, 75), (63, 82, 69, 93), (66, 93, 69, 104), (66, 104, 78, 119),  # じゃ〜ん
                 (146, 66, 158, 86), (155, 86, 162, 96), (124, 94, 143, 105), (136, 104, 154, 113)):  # あっ… ぞろぞろ
        c.heal(rect, {dark})
    column(66, 67, 7, *"TADA!")
    c.text(143, 74, "AH...", dark, "tiny")
    c.text(124, 97, "TROMP", dark, "tiny")
    c.text(131, 105, "TROMP", dark, "tiny")
    c.heal((70, 131, 109, 147), {5, 6})  # ひゅるるる
    c.text(70, 133, "WHOOSH", 5, "text", slope=.1)
    screens.save()


def credits(block, out):  # the staff roll, and おしまい♥: five labels that pop up one by one, four of them two letters wide now
    screens = gfx.Screens(block(STAFF), bpp=2, spare=range(0x2E0, 0x300))  # blank ones
    ends = [bytearray(128) for _ in range(5)]
    labels = [screens.canvas(cells, rows=2, plain=True) for cells in ends]
    for c, word in zip(labels, ("TH", "E", "EN", "D", "")):
        c.fill(None, 0)
        for i, letter in enumerate(word):
            c.text(i * 16 + 8, 3, letter, 3, "text", align="c")
    c = screens.canvas(block(STAFF_MAP), rows=96)
    for y in range(16):
        labels[4].px[y][:16] = c.px[62 * 8 + y][112:128]  # the heart after しおぴ〜
    keep = {54: (88, 104), 59: (144, 192), 62: (112, 128)}  # a small drawing, A・H, the heart
    for row, *words in STAFF_LINES:
        a, b = keep.get(row, (0, 0))
        for rect in ((0, row * 8, a, row * 8 + 16), (b, row * 8, 256, row * 8 + 16)):
            c.fill(rect, 0)
        for x, align, word in words if isinstance(words[0], tuple) else [(128, "c", words[0])]:
            c.text(x, row * 8 + 3, word, 3, "text", align=align, gap=int(word.isupper()))
    screens.save()
    for i, cells in enumerate(ends):
        w, at = 2 if i == 4 else 4, FREE + i * 10
        out[ENDS + i * 2:ENDS + i * 2 + 2] = (0x8000 | at & 0x7FFF).to_bytes(2, "little")
        out[at:at + 2 + 2 * w] = bytes((2, w, *cells[0:w * 2:2], *cells[64:64 + w * 2:2]))


SCREENS = [trial, bet, results, menu, stage, portraits, day_off, intro_cards, intro_noises, manga, credits]
