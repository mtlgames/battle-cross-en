"""gfx_screens.py: whole screens drawn by tile maps (rows G02-G24 of docs/re/graphics.md), on gfx.Screens canvases."""
import gfx

TRIAL, TRIAL_RESULT, TRIAL_HELP = 0x0E8C63, 0x0EB96C, 0x0EBF31
BET, BET_TABLE = 0x0E0000, 0x0EF86A  # and two maps that lie unpacked in the ROM:
ODDS, GRID = 0x03BE47, 0x03C647
MENU, TALLY = 0x0A66AA, 0x0EFE14
STAGE, PRAISE = 0x0AD42D, (0x09F8FA, 0x09F910, 0x09F926, 0x09F93C)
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
    for y, word, count in ((56, "DOTS", "DOTS"), (80, "SLIMES", "HITS"), (104, "TIME", None), (128, "TOTAL", None)):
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
    odds.fill((24, 88, 96, 104), 10)
    x = 29
    for letter, colour in zip("Oyaji's Tips", (9, 5, 7, 1, 7, 5, 13, 0, 9, 5, 7, 13)):
        if letter != " ":
            odds.text(x + (letter == "'"), {"y": 93, "j": 91, "p": 93, "a": 93, "s": 93, "'": 91}.get(letter, 91), letter, colour, edge=15)
        x += round(gfx.face("text").getlength(letter))
    heart = [row[209:216] for row in odds.px[121:128]]
    odds.fill((168, 120, 216, 128), 10)
    odds.fill((209, 104, 224, 112), 10)
    odds.text(167, 119, "to begin", 15)
    for y, row in enumerate(heart):
        odds.px[121 + y][214:221] = row
    grid = screens.canvas(out, GRID)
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
    for t, text in ((0x100, "ON FIRE!!"), (0x108, "GOOD FORM"), (0x140, "SO-SO"), (0x148, "BAD FORM"), (0x180, "LONG SHOT"),
                    (0x188, "HOPELESS")):
        c = gfx.Canvas(block(BET), range(t, t + 8), 8)
        c.fill(None, 10)
        c.text(32, 2, text, 15, "bold", align="c")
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
        c.save()


def stage(block, out):  # いろは board, the praise written with its letters, the plaque and the two scrolls of the story stage
    # A-P sit where the game looks for the 16 kana ($93:DE89); the praise needs three more
    corners = dict(zip("ABCDEFGHIJKLMNOPRT!", (0x40, 2, 4, 6, 8, 0xA, 0xC, 0xE, 0x20, 0x22, 0x24, 0x26, 0x28, 0x2A, 0x2C, 0x2E, 0x42, 0x44, 0x46)))
    for letter, t in corners.items():
        c = gfx.Canvas(block(STAGE), (t, t + 1, t + 16, t + 17), 2)
        c.fill(None, 15)
        c.text(8, 0 if letter == "M" else 1, letter, 11, "slogan20", align="c")
        c.save()
    for o, word in zip(PRAISE, ("CHAMP", "GREAT", "NICE!", "FINE")):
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


SCREENS = [trial, bet, results, menu, stage]
