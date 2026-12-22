"""gfx_story.py: the story pictures (96x64, rows G30-G52 of docs/re/graphics.md). One function a picture, on a gfx.Canvas."""
from gfx import RING, SHADOW

A, B, C, D, OVER = 0x0B51F5, 0x0BA525, 0x0BDAB0, 0x0C07BB, 0x0B0D6F


def walking(c):  # てくてく
    c.heal((60, 0, 96, 12), {12, 13, 14}, "h")
    c.heal((77, 12, 96, 26), {12, 13, 14}, "h")
    c.text(66, 1, "tap", 12)
    c.text(95, 22, "tap", 12, align="r")  # below the tuft of his hair


def poster(c):  # バトルクロス 開催! 世界がキミを
    for rect in ((5, 0, 90, 17), (5, 17, 16, 22), (80, 17, 90, 22)):
        c.heal(rect, {1, 2, 3, 4, 5, 9, 10, 11, 12})
    c.text(47, 4, "BATTLE CROSS", 5, edge=10, around=SHADOW, align="c")
    c.fill((18, 17, 77, 37), 11)
    c.text(48, 19, "IS ON!", 12, "slogan22", align="c")
    c.heal((14, 53, 80, 64), {12, 13, 14, 1, 10})
    c.text(47, 55, "THE WORLD...", 12, align="c")


def dreaming_track(c):  # うっとり, ステキ…
    c.heal((54, 1, 96, 21), {12, 13})
    c.text(93, 6, "SWOON...", 12, "tiny", align="r")
    c.fill((4, 44, 34, 51), 15)
    c.text(5, 45, "COOL...", 1, "tiny")


def hooray(c):  # やったネ, either side of him
    c.heal((0, 16, 30, 44), {1, 5, 12, 13})
    c.fill((29, 32, 35, 44), 15, on={1, 5, 12, 13, 14})
    c.shape([(35, 38), (24, 42), (24, 46), (35, 39)], 4, on={15})
    c.heal((66, 16, 96, 48), {1, 5, 12, 13})
    c.heal((61, 32, 66, 40), {5, 12, 13})
    c.shape([(60, 37), (95, 55), (95, 63), (60, 39)], 5, on={4, 15})
    c.fill((64, 31, 70, 32), 2, on={1})  # the た's dark rim by his sleeve
    c.fill((62, 32, 70, 38), 15, on={1, 2})
    c.fill((25, 32, 32, 36), 15, on={8})  # the yellow ray's edges
    c.fill((8, 19, 9, 21), 8)
    c.text(5, 22, "HOO", 5, "tall", edge=12, around=SHADOW)
    c.text(92, 22, "RAY!", 5, "tall", edge=12, around=SHADOW, align="r")


def card(c):  # お店 きてね
    c.heal((12, 0, 46, 15), {12, 13}, rim={11})
    c.heal((24, 5, 68, 36), {12, 13}, rim={11})
    c.text(13, 4, "COME", 12, slope=-.35)
    c.text(27, 13, "SEE ME!", 12, slope=-.35)


def arrival(c):  # 参上
    c.heal((0, 0, 26, 19), {1, 2, 5}, "h")
    c.heal((0, 19, 16, 26), {1, 2, 5}, "h")
    c.fill((11, 19, 19, 25), 8, on={1, 2, 5})
    c.fill((19, 20, 21, 21), 15, on={2, 5})  # the last stroke's end, above the hair
    c.fill((19, 21, 22, 23), 8, on={2, 5})
    c.heal((28, 0, 52, 15), {1, 5, 2}, "h")
    c.shape([(0, 0), (46, 0), (33, 20), (0, 20)], 15, on={8})  # the burst's edge, straight again
    c.shape([(47, 0), (50, 0), (50, 20), (34, 20)], 8, on={15})
    c.text(3, 0, "WE'RE", 5, edge=15)
    c.text(3, 10, "HERE!", 5, edge=15, on={8, 15, 5})


def nailed_it(c):  # き、決まった…
    c.heal((69, 0, 96, 12), {12, 13, 14})
    c.heal((71, 12, 96, 48), {12, 13, 14})
    c.fill((66, 24, 96, 47), 15, on={4})  # the two swirls the letters would cut up
    c.text(95, 13, "N-", 12, align="r", edge=15)
    c.text(95, 24, "NAILED", 12, align="r", edge=15)
    c.text(84, 35, "IT...", 12, align="r", edge=15)


def win(c):  # かち
    c.heal((2, 0, 27, 17), {1, 2})
    c.heal((74, 0, 96, 13), {1, 2})
    c.heal((82, 10, 94, 19), {1, 2})
    c.text(4, 4, "WE", 1)
    c.text(94, 2, "WIN", 1, align="r")  # a ! would push the W behind Oyaji's headband


def sunset(c):  # きゅ〜 ぐるるる
    c.heal((4, 0, 15, 22), {12, 13}, "h")
    c.heal((12, 20, 17, 28), {12})
    c.heal((15, 8, 24, 48), {12, 13}, "h")
    c.fill((14, 24, 15, 25), 7, on={13})
    for x, y, word in ((6, 1, "GRR"), (19, 8, "RUMBLE")):
        for k, letter in enumerate(word):
            c.text(x, y + k * 6 + (k if x > 9 else 0), letter, 12, "bold", align="c")


def fastest(c):  # 世界最速! うわはは うわはは
    c.fill((59, 0, 66, 10), 15, on={1, 5, 8})  # the !, up to the outline of his head
    c.fill((57, 10, 61, 14), 15, on={2, 5, 8})
    c.heal((0, 0, 57, 16), {5, 8, 1})
    c.heal((0, 16, 55, 20), {5, 8, 1})
    c.heal((2, 18, 34, 64), {12, 13}, "h")
    c.heal((32, 18, 56, 44), {12, 13}, "h")
    c.heal((32, 44, 47, 58), {12, 13}, "h")
    c.heal((47, 44, 56, 58), {12}, "h")  # 13 is the outline of his sleeve here
    c.text(2, 0, "WORLD'S", 5, edge=8, around=SHADOW)
    c.text(6, 11, "FASTEST!", 5, edge=8, around=SHADOW)
    for x, y, word in ((4, 26, "BWA"), (12, 38, "HA HA"), (14, 50, "HA"), (36, 28, "HA"), (33, 50, "HA")):
        c.text(x, y, word, 12)  # straight on the flames, as the kana were


def shirt(c):  # 速
    c.heal((62, 34, 81, 49), {6, 7})
    c.text(72, 36, "GO!", 7, align="c")


def dreaming_girls(c):  # うっとり
    c.heal((0, 0, 28, 14), {1, 4, 5, 15})
    c.fill((23, 9, 27, 10), 12)  # the top of the thought bubble, which the り covered
    for rect in ((23, 10, 27, 11), (22, 11, 27, 12), (22, 12, 28, 13)):
        c.fill(rect, 8)
    c.text(1, 3, "SWOON", 5, "tiny", edge=15)


def easy(c):  # よゆう よゆう かかって こんかい
    c.fill((0, 0, 35, 22), 15)
    c.fill((61, 0, 96, 22), 15)
    c.heal((0, 42, 37, 60), {2, 3, 15, 4})
    c.heal((58, 42, 96, 58), {2, 3, 15, 4})
    c.heal((66, 58, 96, 63), {2, 3, 15, 4})
    c.text(17, 5, "TOO", 7, "tall", edge=6, around=SHADOW, align="c")
    c.text(94, 5, "EASY!", 7, "tall", edge=6, around=SHADOW, align="r")
    c.text(3, 47, "BRING", 15, edge=3)
    c.text(93, 47, "IT ON!", 15, edge=3, align="r")


def manga(c):  # 人生。すなわち 走ること。 ははははは ちくしょ〜
    c.heal((45, 0, 96, 32), {5, 10}, "h")
    c.heal((45, 32, 66, 37), {5, 10}, "h")
    c.fill((88, 31, 96, 34), 15, on={5, 10})
    c.heal((1, 23, 16, 50), {12, 13, 14, 1, 2}, "h")
    c.heal((1, 50, 16, 64), {12, 13}, "h")
    c.fill((53, 26, 64, 44), 15, on={1, 12, 13, 14})
    c.fill((59, 40, 67, 44), 15, on={1, 12})
    c.fill((60, 44, 66, 51), 15, on={1, 12, 13, 14})
    c.fill((61, 51, 69, 64), 15, on={1, 12, 13, 14})
    c.text(49, 2, "LIFE IS", 5, edge=10, around=SHADOW)
    c.text(53, 14, "A RACE.", 5, edge=10, around=SHADOW)
    for i in range(5):
        c.text(9 + i % 2, 23 + i * 6, "HA", 12, "small", align="c")
    c.text(43, 36, "DARN!", 12, "tiny")


def tv(c):  # バトルクロス 開催!
    c.heal((11, 5, 81, 16), {5}, "v")
    c.heal((14, 42, 64, 57), {5}, "h")
    c.fill((46, 48, 50, 57), 15)
    c.text(12, 8, "BATTLE", 5)  # a pixel less than a space between them, and below the round corners
    c.text(85, 8, "CROSS", 5, align="r")
    c.text(16, 45, "IS ON!", 5, edge=15)


def queen(c):  # ホホホ
    c.heal((2, 0, 15, 11), {1, 15, 2})
    c.fill((2, 12, 14, 23), 15)
    c.fill((2, 23, 11, 34), 15)
    for x, y in ((3, 2), (3, 14), (2, 25)):
        c.text(x, y, "HO", 1, edge=15)


def laugh(c):  # お〜ほほほ
    c.fill((0, 0, 55, 14), 15)
    c.text(1, 1, "OHH HO", 12)
    c.text(12, 12, "HO HO!", 12, edge=15)


def feast(c):  # バトルクロス 開催! 優勝賞金 豪華食事付
    c.heal((11, 0, 82, 11), {5, 8}, "h")
    c.heal((1, 30, 49, 44), {5}, "h")
    c.fill((5, 43, 49, 47), 15, on={7})
    c.fill((0, 47, 50, 56), 6)
    c.fill((50, 11, 90, 14), 15)
    c.text(49, 1, "BATTLE CROSS", 5, edge=15, align="c")
    c.text(4, 33, "IS ON!", 5, edge=15)
    c.text(1, 49, "GRAND PRIZE", 7, "tiny")
    c.fill((50, 14, 90, 64), 8)
    c.fill((51, 15, 89, 63), 15)
    c.text(70, 18, "WITH A", 12, "small", align="c")
    c.text(70, 26, "FANCY", 5, align="c")
    c.text(70, 38, "FEAST", 5, align="c")
    c.text(70, 50, "TOO!", 12, "small", align="c")


def snack(c):  # ポテチ on the bag, which runs on past the picture's edge
    c.heal((78, 32, 96, 45), {7})
    c.text(75, 33, "CHIPS", 7, "tiny", edge=11, slope=-.4)


def food_dream(c):  # うっとり…; じゅる
    c.heal((62, 0, 96, 9), {12, 13})
    for y in range(36, 64):  # right of the panel's slanted border, which is black too
        c.heal((58 - (y - 36) // 2, y, 62, y + 1), {12, 13}, "h")
    c.text(95, 1, "SWOON...", 12, "tiny", align="r")
    for k, x in enumerate((61, 59, 58, 56, 53)):
        c.text(x, 34 + k * 6, "SLURP"[k], 12, "tiny", align="c")


GROWLS = (2, 17, "GRRR"), (6, 33, "GROWL"), (1, 49, "RUMBLE"), (67, 17, "GROWL"), (70, 33, "GRRR"), (66, 49, "RUMBLE")


def wallpaper(c, ink, paper, off_limits=(0, 0, 0, 0), words=()):
    """食 all over the wall: EAT instead. The wall is what its colours reach from the picture's edge, but for off_limits.
    words: (x, y, word) in the tiny font that get no EAT behind them."""
    wall, new = set(), {(x, y) for x, y in c.spots(None) if x in (0, c.w - 1) or y in (0, c.h - 1)}
    while new := {(x, y) for x, y in new - wall if 0 <= x < c.w and 0 <= y < c.h and c.px[y][x] in ink | paper}:
        wall |= new
        new = {(x + i, y + j) for x, y in new for i, j in RING}
    wall -= set(c.spots(off_limits))
    keep = [row[:] for row in c.px]
    c.heal(None, ink)
    for row in range(-1, 9):
        for col in range(-1, 6):
            x, y = col * 22 + row % 2 * 11, row * 8 + 1
            if not any(y == b and a - 18 < x < a + 5 * len(word) + 3 for a, b, word in words):
                c.text(x, y, "EAT", min(ink), "small", on=paper)
    for x, y in c.spots(None):
        if (x, y) not in wall:
            c.px[y][x] = keep[y][x]


def growls(c, colour, edge):
    for x, y, word in GROWLS:
        c.text(x, y, word, colour, "tiny", edge=edge)


def hungry(c):  # おなかすいた… きゅ〜 ぐるるる
    c.heal((0, 0, 96, 12), {12, 13})
    c.heal((0, 12, 34, 14), {12, 13})
    c.heal((62, 12, 96, 14), {12, 13})
    c.heal((0, 14, 34, 64), {7})
    c.heal((62, 14, 96, 64), {7})
    wallpaper(c, {4}, {8}, words=GROWLS)
    c.text(48, 1, "I'M HUNGRY...", 12, edge=8, align="c")
    growls(c, 7, 8)


def podium(c):  # たべもの… アノ〜…
    c.fill((0, 1, 19, 22), 15, on={12, 13, 14})
    c.fill((69, 0, 90, 24), 15, on={12, 13, 14})
    c.text(2, 4, "UM", 12)
    c.text(3, 16, "...", 12)
    c.text(79, 7, "FOOD", 12, align="c")
    c.text(79, 19, "...", 12, align="c")


def frantic(c):  # 必死…
    c.heal((22, 0, 76, 10), {11})
    c.text(39, 0, "DEAD", 11, "small", align="r")  # either side of the sweat drop, as the kanji were
    c.text(49, 0, "SERIOUS...", 11, "small")


def spotlight(c):
    """Clears the title over the two spotlight pictures: the beam's edges run straight."""
    c.fill((0, 0, 96, 17), 12)
    c.shape([(39, 0), (55, 0), (62, 16), (33, 16)], 15)


def title(c, y=1):
    c.text(48, y, "GAME OVER", 5, "slogan22", edge=8, align="c")


def over_hayato(c):  # げーむ おーばー
    spotlight(c)
    title(c)


def over_oyaji(c):  # げーむ おーばー; あほ〜
    spotlight(c)
    title(c)
    c.fill((1, 27, 13, 64), 12, on={6})
    for k, letter in enumerate("FOOL!"):
        c.text(7, 30 + k * 7, letter, 6, "bold", align="c")


def over_erika(c):  # げーむ おーばー
    c.heal((0, 3, 34, 20), {5, 8})
    c.heal((34, 3, 66, 20), {5, 8})
    c.heal((66, 3, 96, 20), {5, 8})
    title(c, 3)


def over_tsuyoshi(c):  # げーむ おーばー; くるくる
    c.heal((0, 0, 96, 14), {5, 8})
    c.heal((0, 14, 34, 64), {15})
    c.heal((63, 14, 96, 64), {15})
    wallpaper(c, {13}, {12, 14}, (34, 35, 61, 45), GROWLS)  # the sleeves are outlined in the wall's grey
    c.text(48, 1, "GAME OVER", 5, "slogan", edge=8, align="c")
    growls(c, 15, 14)


def over_final(c):  # ゲームオーバー; ほほほ ははは
    c.heal((22, 0, 72, 14), {12})
    c.heal((19, 0, 22, 6), {12}, "v")  # the first は, up to his hair
    c.heal((0, 41, 96, 64), {8})
    c.fill((0, 52, 96, 64), 12)
    c.fill((0, 41, 18, 64), 12)
    c.fill((72, 46, 96, 64), 12)
    for x, y, word in ((23, 1, "HA"), (41, 3, "HA"), (59, 1, "HA")):
        c.text(x, y, word, 12)
    c.text(48, 46, "GAME OVER", 1, "slogan22", edge=8, align="c")


PICTURES = {
    (A, 1): walking, (A, 2): poster, (B, 3): poster, (A, 3): dreaming_track, (A, 4): hooray, (A, 7): card, (A, 9): arrival,
    (A, 10): nailed_it, (A, 11): win, (A, 12): sunset, (B, 1): fastest, (B, 2): shirt, (B, 4): dreaming_girls, (B, 5): easy,
    (B, 7): manga, (C, 2): tv, (C, 3): queen, (C, 4): laugh, (D, 1): snack, (D, 2): feast, (D, 3): food_dream, (D, 4): hungry, (D, 5): podium,
    (D, 6): frantic, (OVER, 0): over_hayato, (OVER, 1): over_oyaji, (OVER, 2): over_erika, (OVER, 3): over_tsuyoshi,
    (OVER, 4): over_final,
}
