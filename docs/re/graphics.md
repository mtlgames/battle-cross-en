# Graphics text survey

Every Japanese element drawn as tiles. Found by a static sweep of all 65 LZ blocks and the raw tile areas, each sheet read
by eye, then checked against the screens a tour reached (intro, menu, passcode, character select, three opening stories, trial).
Offsets are ROM file offsets of LZ blocks; `#n` is the n-th 12x8-tile picture (`tools/pics.py`). To see one:
`tools/lz.py --scan --out work/scan`, then `tools/pics.py` or `tools/bgmap.py MAP TILES`.
State: `todo` until redrawn in English (phase 6).

## Menus and panels

| Row | Where | Source | Japanese | State |
|---|---|---|---|---|
| G01 | main menu buttons | 0xA66AA sprites, two palettes (selected or not) | ばとる, ぐらんぷり, うでだめし, おぷしょん | todo |
| G02 | results banner | 0xA66AA and 0xE0000 | せいせきはっぴょ〜 (drawn せいきはっぴょ, one shared せ) | todo |
| G03 | passcode board and typed code | 0xAD42D (4bpp 16x16 letters) | いろは board, 16 letters; the same tiles write the G04 praise | todo |
| G04 | board praise after a race | `$93:F8F2`, tiles of G03 | にほんいち, よかったね, わりとよい, よいよい | todo |
| G05 | story stage plaque | 0xAD42D | こんかいの ありがたい おことば | todo |
| G06 | story stage scrolls | 0xAD42D | left scroll (small な..., illegible), right seal-script character | todo |
| G07 | odds screen (`bet`), grid (`bet_grid`) | 0xE0000 tiles, labels `$93:F270` | N ばい (odds, every cell), おやぢのよそう panel with a tip (ながしだ! はかくじつ! でゆめみろ! はだめだ! がな だな) | todo |
| G08 | odds screen, grid | 0xE0000 | STARTで はじまるよ♥ panel; さんかして いません (not taking part) in each unused player box | todo |
| G09 | rider condition faces | 0xE0000, maps `$93:F142` | ぜっこうちょ〜, こうちょう, ふ・つ・う, ふちょう…, おまあな, ぜっふちょ〜… | todo |
| G10 | trial tutorial (`trial_help`) and result panel (`trial_result0`) | 0xE8C63, maps 0xEB96C and 0xEBF31 | うでだめし title on both; tutorial: vertical すたあと (green), ごぉる (pink); result: ぽいんと, すらいむ, たいむ, そうごう, small ぽいんと and てん after numbers | todo |
| G12 | backdrop of the menu, battle and trial screens | background tiles (ROM block to find) | イマジニア sign on the left building (Imagineer, the publisher) | todo |
| G11 | race sprite, scrolling sign | 0x20000, 16x16 cells from +0xC100, 19 frames | お休み中 | todo |

## Intro (attract)

| Row | Source | Japanese | State |
|---|---|---|---|
| G20 | tiles 0xA0000, map 0xC9704 | バトルクロス 開催 | todo |
| G21 | map 0xC9893 | 野望 | todo |
| G22 | maps 0xC9BBB + 0xC9CAF, seen through a moving spotlight | あやしい影 | todo |
| G23 | map 0xC9961 | 熱く | todo |
| G24 | map 0xC9A3B | 燃える | todo |
| G25 | 0xC6F1A sprite | ゴォ〜 (sound effect) | todo |
| G26 | 0xCCCB3 sprites | ひ〜っ, いや〜っ (screams) | todo |

## Story pictures (12x8 tiles, one palette each)

| Row | Picture | Japanese | State |
|---|---|---|---|
| G30 | 0xB51F5#1 | てくてく | todo |
| G31 | 0xB51F5#2, 0xBA525#3 (same poster) | バトルクロス 開催! 100000000G 世界がキミを | todo |
| G32 | 0xB51F5#3 | うっとり, ステキ… | todo |
| G33 | 0xB51F5#4 | やったネ | todo |
| G34 | 0xB51F5#7 | お店/きてね card (first line partly cut) | todo |
| G35 | 0xB51F5#9, #10 | #9 参上 (red, `story0E_14`); #10 き、決まった… (`story0E_1A`) | todo |
| G36 | 0xB51F5#11 | かち | todo |
| G37 | 0xB51F5#12 | きゅ〜 ぐるるる, vertical at the left (`story16_0D`) | todo |
| G38 | 0xBA525#1 | 世界最速! うわはは うわはは | todo |
| G39 | 0xBA525#2 | 速 on the shirt | todo |
| G40 | 0xBA525#4 | うっとり | todo |
| G41 | 0xBA525#5 | よゆう よゆう かかって こんかい | todo |
| G42 | 0xBA525#7 | manga page: 人生。すなわち 走ること。; ははははは; ちくしょ〜 (`story09_0A`) | todo |
| G43 | 0xBDAB0#2 | TV: バトルクロス 開催! | todo |
| G44 | 0xBDAB0#3 | ホホホ | todo |
| G45 | 0xBDAB0#4 | お〜ほほほ | todo |
| G46 | 0xC07BB#2 | バトルクロス 開催! 優勝賞金 100000000G 豪華食事付 | todo |
| G47 | 0xC07BB#3 | うっとり…; vertical じゅる by the mouth (drool sound) (`story03_18`) | todo |
| G48 | 0xC07BB#4 | おなかすいた…, きゅ〜, ぐるるる (three times), 食 wallpaper (also in the select portraits, 0xB332E) (`story03_27`) | todo |
| G49 | 0xC07BB#5 | two speech bubbles: たべもの…, アノ〜… (`gp_win3`) | todo |
| G50 | 0xC07BB#6 | 必死 | todo |
| G51 | 0xB0D6F#0-#3 | げーむ おーばー (one per racer); #1 also あほ, #3 also くるくる | todo |
| G52 | 0xB0D6F#4 | ゲームオーバー; grey laughter behind (ほほほ, ははは) (`final_lose0`) | todo |

## Ending and credits

| Row | Source | Japanese | State |
|---|---|---|---|
| G60 | 0xE5057 tiles, map 0xEEB22 | five manga panels: まていきさまら / 変なヤツ… 何あいつ… / ワタシをたおしてからにしろっ!! よろこぶのはじゃ / 行こう行こう♥ あっ… ぞろぞろ / ひゅるるる | todo |
| G61 | font 0x3EE38, map 0xEF00B (3 pages) | staff credits, below | todo |
| G62 | `$93:FAFF`, tiles of G61 | おしまい♥ | todo |
| G63 | 0x3EE38, picture after the letters | small handwriting beside the girl (read zoomed) | todo |

Credits as written: エグゼクティブ プロデューサー 神藏 孝之 / スーパーバイザー・プロデューサー 飯田 祥一 / スーパーバイザー 田代 成治 /
マーケティング ディレクター 飯田 就平 / マーケティング 樫村 英之 / ディレクター 浦本 昌宏 / パブリシティ ディレクター 櫻井 甲一郎 /
プロデューサー 天野 亮司 / プログラマー 天野 亮司, つよし (with a small drawing) / グラフィック いとちゃん, A・H, しおぴ〜♥, 広ちゃん /
TEST PLAYER 武田 厚樹, 阿部 崇, 日野 俊幸 / SPECIAL THANKS 大須賀 篤, 松田 隆, 本間 一郎, ともちゃんのパパ. Check each kanji
against the zoomed page before romanizing.

## Already English

Title logo, PUSH START, IMAGINEER, DRIVER/RACE/LAP/RESULT labels, OPTION screen, race HUD, HIT/GO/NO sprites, course signs (WELCOME).

## Where to see each row

Names in `code` are scenes of `tools/debug/scenes.tsv` (proof shots in `work/states/`). Story pictures: `storyCC_OO`, one per
picture; G01 `menu_*`, G02 `battle_tally` and `bet_table`, G03 `passcode`, G04 `battle_praise0-3`, G05 and G06 every story page,
G09 `bet`, G11 `battle_absent` (the race screens of drivers who are nobody), G12 `menu_*`, G20-G26 `intro` (a shot per part), G51 `gp_lose0-3`, G60-G62 `credits`
(a shot per page). Still open: G06's left scroll is illegible, and G63's place is a guess (the drawing beside つよし on the
プログラマー page).
