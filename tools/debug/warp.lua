-- Debug warp: from a cold boot, drive the game to one scene of tools/debug/scenes.tsv and stop there.
--   emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='menu_battle'" --frames 900 --sheet
--   scene_states.py regen also passes SCENE_FLAG/SCENE_VAL (the RAM byte proving the scene is reached): this logs
--   "SCENE_OK <scene>" / "SCENE_FAIL <scene>" each time that check flips, and the last line must be SCENE_OK.
--   Without SCENE: --var WIN=1 ends every race after a second with player 1 first (LOSE=1: last), for playtests.
--   String viewer: SCENE 'view_race' (menu, grandprix, trial, race, story00-story1A by chapter in hex) shows the group's
--   strings in the story page box, a shot each; --var FROM=0 --var TO=9 picks some.
-- How each screen works (tasks, screen ids, passcodes, story scripts): docs/re/screens.md.

local MEM, ROM = emu.memType.snesMemory, emu.memType.snesPrgRom
local function peek(a) return emu.read(0x7E0000 + a, MEM) end
local function poke(a, v) emu.write(0x7E0000 + a, v, MEM) end
local function rom(a) return emu.read((a & 0x7F0000) // 2 + (a & 0x7FFF), ROM) end -- CPU address, LoROM
local function rom16(a) return rom(a) | rom(a + 1) << 8 end

local SCREEN, MENU_ITEM, PLAYER_KIND = 0x1C29, 0x1C1F, 0x06CC
local CHAPTER, CLEARED, COURSE, PAGE_OP = 0x1C2F, 0x1C30, 0x1C32, 0x1B6B

-- Steps run in a coroutine, one resume a frame.
local function wait(n) for _ = 1, n do coroutine.yield() end end
local function till(cond) while not cond() do coroutine.yield() end end
local function screen(id) till(function() return peek(SCREEN) == id end) end
local function press(b, gap)
  L.press(b, 6)
  L.press("-", gap or 30)
  till(L.route_done)
end

-- Races: end one by the attract demo's timer ($06BE demo flag, $0CF4 frames left), then set the finishing order.
local order -- order[i] = place (0-5) of driver i
local function in_race() return peek(0x58) == 0x80 end
L.on_exec(0x818254, 0x818254, function()
  if order then
    for i = 0, 5 do
      poke(0x06C0 + i, order[i + 1])
      poke(0x0714 + i, 0)
    end
  end
end)
local FIRST, LAST = { 0, 1, 2, 3, 4, 5 }, { 5, 0, 1, 2, 3, 4 }
local function race(places)
  till(in_race)
  wait(60)
  order = places
  poke(0x0CF4, 1)
  poke(0x0CF5, 0)
  poke(0x06BE, 1)
  till(function() return not in_race() end)
end
local function result(id) screen(0) screen(id) end -- the screen after a race: faded out first

-- Type 16 letters a frame. The text task ($92:E574) draws on without a pause while $1C86 is 0, so it must get a 1
-- once the text is over or the draw queue ($03B8 bytes) is half full.
local fast = false
L.on_exec(0x92E579, 0x92E579, function()
  if fast then poke(0x1C86, (peek(0x1C7A) == 0 or peek(0x03B8) >= 0x80) and 1 or 0) end
end)
-- The English engine (asm/text.asm) never gets to that address and watches the queue itself.
if rom(0x92E574) == 0x22 then
  L.on_exec(0x92E574, 0x92E574, function() if fast then poke(0x1C86, 0) end end)
end

local function menu(item) -- main menu, then its item 0-3
  till(function() return peek(MENU_ITEM) == 0 and peek(0x1B02) == 1 and L.frame > 60 end) -- the intro task runs
  while peek(0x1B05) == 0 do press("start") end
  fast = true -- the greeting
  screen(1)
  fast = false
  if item then
    poke(MENU_ITEM, item)
    press("start")
  end
end

-- A passcode as the game writes it ($92:B48E): five values from racer 0-3, course and cleared-racer bits.
local function passcode(racer, course, cleared)
  local function find(ptr, v)
    local t = 0x870000 | rom16(ptr)
    for i = 0, 15 do if rom(t + i) == v then return i end end
    error("no passcode for this value")
  end
  local code = { 0, cleared, find(0x92B528, course), find(0x92B530, racer + 1) }
  code[5] = (code[1] + code[2] + code[3] + code[4]) & 15
  for i, v in ipairs(code) do poke(0x1C43 + i, v) end
  poke(0x1C3B, 5) -- as if the fifth letter was just entered
end

local NO_COURSE, ANY_COURSE = 0, 2 -- passcodes only know courses 0 (none yet), 2, 5 and 7

local at_stage -- pokes made when the grand prix loop ($92:B1B6) starts its next stage
L.on_exec(0x92B1B6, 0x92B1B6, function()
  if at_stage then
    for a, v in pairs(at_stage) do poke(a, v) end
    at_stage = nil
  end
end)

local function passcode_screen() -- until its prompt is typed: a string cut off leaves the next one's counters wrong
  menu(1)
  screen(4)
  fast = true
  wait(5)
  till(function() return peek(0x1C7A) == 0 end)
  fast = false
end

local function grandprix(stage)
  passcode_screen()
  stage[0x1C8C] = 4 -- the text speed the first story page sets; the winning pages rely on it
  at_stage = stage
  passcode(0, ANY_COURSE, 0)
end

local function on_story(chapter) till(function() return peek(SCREEN) == 5 and peek(CHAPTER) == chapter end) end

-- Story chapter from script offset `op`. The winning chapters 08-0B draw with their racer's art, so the stage starts as
-- racer 0-3's and turns into the chapter once that is loaded ($92:B209).
local function story(chapter, op, course)
  local racer = chapter >= 8 and chapter <= 0x0B and chapter - 8 or chapter
  local first = true
  L.on_exec(0x92B209, 0x92B209, function()
    if first and peek(CHAPTER) == racer then
      poke(CHAPTER, chapter)
      first = false
    end
  end)
  grandprix({ [CHAPTER] = racer, [0x1C2E] = 0, [PAGE_OP] = op, [0x1B69] = 0xFF, [COURSE] = course or ANY_COURSE })
  on_story(chapter)
end

-- The end of a grand prix as the game reaches it: racer 0-3 has more points than the rivals, or fewer
local function gp_end(racer, won)
  grandprix({ [CHAPTER] = racer, [PAGE_OP] = 0, [0x1B69] = won and 3 or 2, [0x1C34] = won and 9 or 0, [0x1C35] = 5 })
  on_story(racer + (won and 8 or 4))
end

-- The last race (chapters 0E-11): won when both rivals finished behind first place
local function final_end(racer, won)
  grandprix({ [CHAPTER] = 0x0E + racer, [PAGE_OP] = 0, [CLEARED] = 0x0F, [0x1B69] = won and 3 or 2,
    [0x06C4] = won and 4 or 0, [0x06C5] = 5 })
  on_story(racer + (won and 0x16 or 0x12))
end

-- Credits from the script op F1 at the end of chapter 16, to page `n` (1-10) or, without n, to the closing おしまい.
-- Each page stays 300 frames ($92:EE86); the pages before the wanted one get 44.
local function credits(n)
  local page, over = 0, false
  L.on_exec(0x92EE8C, 0x92EE8C, function()
    page = page + 1
    L.shot(string.format("credits_%02d.png", page))
  end)
  L.on_exec(0x92EEA3, 0x92EEA3, function() -- PLX: the loop's frames left
    local at = emu.getState()["cpu.sp"] + 1
    if page ~= n and peek(at) + peek(at + 1) * 256 > 44 then
      poke(at, 44)
      poke(at + 1, 0)
    end
  end)
  L.on_exec(0x92EE21, 0x92EE21, function() poke(0x1B04, 0) end) -- おしまい waits for the rabbit's walk (task 2): end it
  L.on_exec(0x92EE65, 0x92EE65, function() over = true end)
  grandprix({ [CHAPTER] = 0x16, [0x1C2E] = 0, [PAGE_OP] = 0x12, [0x1B69] = 0xFF, [COURSE] = ANY_COURSE })
  till(function() return over or page == n end)
end

-- The attract intro: one shot (intro_<step>.png) of each part, WAIT frames into its step ($1C23)
local INTRO = { [0x04] = 40, [0x08] = 100, [0x13] = 40, [0x17] = 100, [0x20] = 160, [0x25] = 100, [0x30] = 40, [0x34] = 100,
  [0x3F] = 40, [0x43] = 80, [0x46] = 60 }
local function intro()
  while peek(0x1C23) < 0x46 do
    local step = peek(0x1C23)
    if INTRO[step] then
      wait(INTRO[step])
      L.shot(string.format("intro_%02X.png", step))
    end
    till(function() return peek(0x1C23) ~= step end)
  end
end

-- String viewer: shows strings through the story page's own box and draw routine ($92:BF2F), one shot each
-- (<group>_<index>.png in the run folder). FROM/TO pick indexes.
local TABLES = { menu = { 0x93B8A0, 5, 15, 3 }, grandprix = { 0x93C07A, 9, 16, 4 }, trial = { 0x93DFDF, 21, 32, 2 },
  race = { 0x93E1DA, 13, 32, 4 } }
local tab, count, cols, rows, id -- what the box shows
local function pick(group)
  local ch = tonumber(group:match("^story(%x%x)$") or "", 16)
  if ch then
    tab, cols, rows = rom16(0x92BF74 + 2 * ch), 32, 4
    local stop = 0xC240 -- where the strings start: the last table's end
    for i = 0, 26 do
      local t = rom16(0x92BF74 + 2 * i)
      if t > tab and t < stop then stop = t end
    end
    tab, count = 0x930000 | tab, (stop - tab) // 2
  else
    tab, count, cols, rows = table.unpack(TABLES[group] or error("warp.lua: no group " .. group))
  end
  id = FROM or 0
end
local function view(groups)
  story(0, 0)
  till(function() return peek(PAGE_OP) > 3 end)
  fast = true
  till(function() return peek(0x1C7A) == 0 end)
  L.on_exec(0x92B64F, 0x92B64F, function() poke(PAGE_OP, 4) end) -- always a one-string op
  L.on_exec(0x92BF73, 0x92BF73, function() -- the box is set up: swap in our string
    local p = rom16(tab + 2 * id)
    poke(0x1C80, p & 0xFF)
    poke(0x1C81, p >> 8)
    poke(0x1C82, cols)
    -- trial score comments; menu help, whose fourth row the original takes from the next string
    local four = tab == TABLES.trial[1] and (id == 0 or (id > 15 and id < 20)) or tab == TABLES.menu[1] and id < 4
    poke(0x1C84, four and 4 or rows)
  end)
  for _, group in ipairs(groups) do
    pick(group)
    while id <= (TO or count - 1) do
      L.press("b", 5)
      L.press("-", 1)
      till(function() return peek(0x1C7A) ~= 0 end)
      till(function() return peek(0x1C7A) == 0 and L.route_done() end)
      wait(4) -- the last letters reach VRAM
      L.shot(string.format("%s_%02d.png", group, id))
      id = id + 1
    end
  end
end

local function battle(kinds) -- battle set-up; kinds: driver 1-6, 0 player, 1 computer, 3 nobody
  menu(0)
  screen(2)
  wait(40)
  if kinds then
    for i, v in ipairs(kinds) do poke(PLAYER_KIND + i - 1, v) end
    wait(10)
    press("start")
  end
end

local function course(n) -- battle's course page, turned to course 0-9 (9 is hidden: only while L or R is held)
  poke(0x06BA, (n + 9) % 10)
  press("l+right", 60)
  till(function() return peek(0x06BA) == n end)
end
local function courses() -- every course name, a shot each
  battle({ 0, 1, 1, 1, 1, 1 })
  wait(100)
  for n = 0, 9 do
    course(n)
    L.shot(string.format("course_%02d.png", n))
  end
end
local function course_race(n)
  battle({ 0, 1, 1, 1, 1, 1 })
  wait(100)
  course(n)
  press("start")
  till(in_race)
end

local function party(step) -- betting: nobody drives
  battle({ 1, 1, 1, 1, 1, 1 })
  screen(0x0B)
  if step then
    poke(0x1C2F, step.races or 2)
    poke(0x1C3F, 2)
    wait(20)
    press("start")
    till(function() return peek(SCREEN) == 0x0E end)
    fast = true -- the announcer
    if step.bet then
      while peek(SCREEN) ~= 6 do press("b") end
      fast = false
    end
  end
end

local function bet_grid(step) -- the odds grid; with step.amount the first cell (1-2) is open for a bet
  party({ bet = true, races = step and step.races })
  wait(30)
  press("start")
  till(function() return peek(0x1C92) == 0x21 end)
  wait(60)
  if step and step.amount then press("b") end
end

local function bet_race(step) -- bet on 1-2, race, then the payout
  bet_grid({ amount = true, races = step.races })
  press("up")
  press("b")
  press("start", 60)
  if not in_race() then press("start") end
  race(FIRST)
  screen(6)
  wait(200) -- the payout counts up
  if step.broke then -- the check for a player with no money left: zero player 1's five digits
    L.on_exec(0x92C401, 0x92C401, function() for i = 0, 4 do poke(0x3000 + i, 0) end end)
  end
end

local function bet_end(step) -- past the payout: the announcer's closing page, then the final table
  bet_race(step)
  while peek(SCREEN) == 6 do press("b") end
  screen(0x0E)
  fast = true
  if step.table then while peek(SCREEN) ~= 0x0F do press("b") end end
end

local function battle_end(places, times) -- one race, then `times` presses past the result
  battle({ 0, 1, 1, 1, 1, 1 })
  wait(120)
  press("start")
  race(places)
  result(2)
  for _ = 1, times do press("start", 120) end
end

local function gp_result(chapter, total) -- the first grand prix race's result, or the points table after it
  story(chapter, 0, NO_COURSE)
  wait(60)
  press("start")
  race(FIRST)
  result(2)
  if total then
    press("start")
    result(2)
  end
end

local function trial(score) -- a trial race, then its result panel and the comment for that score
  menu(2)
  screen(2)
  wait(60)
  if score then
    L.on_exec(0x92F844, 0x92F844, function()
      poke(0x1C34, score & 0xFF)
      poke(0x1C35, score >> 8)
    end)
  end
  press("start")
  race(FIRST)
  result(0x0A)
end

local function pause(menus, quit) -- a race, then its pause panel; quit: leave the race there ($071A = 1)
  menus()
  press("start")
  till(in_race)
  wait(400)
  press("start")
  if quit then
    poke(0x071A, 1)
    press("start")
  end
end

local function rich() -- 99999 in every player's purse ($3000, five digits each) once the odds grid is up
  local done = false
  L.on_frame(function()
    if not done and peek(0x1C92) == 0x21 then
      for i = 0, 24 do poke(0x3000 + i, 9) end
      done = true
    end
  end)
end

local SCENES = {
  title = function() till(function() return peek(0x1C23) == 0x04 end) press("start") till(function() return peek(0x1B65) == 1 end) end,
  menu_battle = function() menu() end,
  menu_gp = function() menu() press("right") end,
  menu_trial = function() menu() press("down") end,
  menu_option = function() menu() press("right") press("down") end,
  option = function() menu(3) end,
  battle_setup = function() battle() end,
  battle_course = function() battle({ 0, 1, 1, 1, 1, 1 }) end,
  battle_race = function() battle({ 0, 1, 1, 1, 1, 1 }) wait(120) press("start") till(in_race) end,
  battle_absent = function() -- drivers 3-6 are nobody: their screens scroll お休み中
    battle({ 0, 1, 3, 3, 3, 3 })
    wait(120)
    press("start")
    till(in_race)
    wait(200) -- the coffee mugs
    for i = 1, 6 do
      wait(14)
      L.shot(string.format("absent_%02d.png", i))
    end
  end,
  courses = courses,
  battle_result =function() battle_end(FIRST, 0) end,
  party_setup = function() party() end,
  party_races = function() -- the second line's prompt, with a multitap plugged in
    L.on_read(0x7E0153, 0x7E0153, function() return 1 end)
    party()
    wait(20)
    press("down")
  end,
  bet_hello = function() party({}) end,
  bet = function() party({ bet = true }) end,
  bet_faces = function() -- all six conditions at once; the game draws them by chance
    L.on_exec(0x92D310, 0x92D310, function()
      for i, face in ipairs({ 8, 0, 1, 4, 2, 3 }) do poke(0x1C4D + i, face) end
    end)
    party({ bet = true })
  end,
  passcode = passcode_screen,
  passcode_error = function() passcode_screen() poke(0x1C44, 1) poke(0x1C3B, 5) end,
  select = function() passcode_screen() poke(0x1C3B, 5) screen(3) end,
  trial_menu = function() menu(2) screen(2) end,
  trial_help = function() menu(2) screen(2) wait(60) press("down") press("start") screen(9) end,
  trial_race = function() menu(2) screen(2) wait(60) press("start") till(in_race) end,
  race_pause = function() pause(function() battle({ 0, 1, 1, 1, 1, 1 }) wait(120) end) end,
  trial_quit = function() pause(function() menu(2) screen(2) wait(60) end, true) result(2) wait(60) end, -- back on the menu
  trial_max = function() -- the longest numbers the panel can get
    L.on_exec(0x92F205, 0x92F205, function()
      for a, v in pairs({ [0x1C34] = 100, [0x1C35] = 0, [0x1474] = 100, [0x1475] = 0, [0x147A] = 100 }) do poke(a, v) end
    end)
    trial()
  end,
  bet_max = function() -- five players with 99999 each
    rich()
    L.on_exec(0x92C8E5, 0x92C8E5, function() poke(0x1C2E, 5) end)
    bet_grid({ amount = true })
  end,
  trial_result0 = function() trial(50) end,
  trial_result1 = function() trial(150) end,
  trial_result2 = function() trial(250) end,
  trial_result3 = function() trial(300) end,
  no_pad = function() menu() L.on_read(0x7E0155, 0x7E0155, function() return 0 end) end,
  intro_no_pad = function() -- LZ block $42; the winner stage shows it too
    screen(0x0C)
    L.on_read(0x7E0155, 0x7E0155, function() return 0 end)
  end,
  battle_tally = function() battle_end(FIRST, 1) end,
  battle_share = function() -- how the win is shared out: only with two or more players
    L.on_exec(0x929A39, 0x929A39, function() poke(PLAYER_KIND + 1, 0) poke(0x1C2F, 4) end)
    battle_end(FIRST, 2)
  end,
  bet_grid = function() bet_grid() end,
  bet_amount = function() bet_grid({ amount = true }) end,
  bet_payout = function() bet_race({}) end,
  bet_over = function() bet_end({ races = 1 }) end,
  bet_broke = function() bet_end({ broke = true }) end,
  bet_table = function() bet_end({ races = 1, table = true }) end,
  gp_result = function() gp_result(0x0C) end,
  gp_total = function() gp_result(0x0C, true) end,
  credits = function() credits() end,
  intro = intro,
  view_racers = function() view({ "story00", "story01" }) end,
  view_racers2 = function() view({ "story02", "story03" }) end,
  view_rest = function()
    view({ "story04", "story05", "story06", "story07", "story08", "story09", "story0A", "story0B", "story0C" })
  end,
  view_rest2 = function() view({ "story0D", "story0E", "story12", "story16", "story1A" }) end,
  view_other = function() view({ "menu", "grandprix", "trial", "race" }) end,
}
for n = 1, 10 do SCENES["credits" .. n] = function() credits(n) end end
for r = 0, 3 do
  SCENES["battle_praise" .. r] = function() -- the winner on stage; the game picks one of four boards at random
    L.on_exec(0x92A47D, 0x92A47D, function() poke(0x0100, r) end)
    battle_end(FIRST, 2)
  end
  SCENES["gp_lose" .. r] = function() gp_end(r, false) end
  SCENES["gp_win" .. r] = function() gp_end(r, true) end
  SCENES["final_lose" .. r] = function() final_end(r, false) end
  SCENES["final_win" .. r] = function() final_end(r, true) end
end

local function run()
  local ch, op = SCENE:match("^story(%x%x)_(%x%x)$")
  if ch then return story(tonumber(ch, 16), tonumber(op, 16)) end
  local n = SCENE:match("^race(%d)$")
  if n then return course_race(tonumber(n)) end
  local group = SCENE:match("^view_(%w+)$")
  if group and not SCENES[SCENE] then return view({ group }) end
  if not SCENES[SCENE] then error("warp.lua: no scene " .. SCENE) end
  SCENES[SCENE]()
end

-- Text coverage: log "TEXT <address>" the first time the game reads a string of build/strings.tsv (English build only)
if rom(0x92E574) == 0x22 then
  local new, banks = {}, {}
  for line in io.lines(ROOT .. "build/strings.tsv") do
    local a = tonumber(line:match("\t(%x+)$"), 16)
    new[a] = true
    local b = banks[a >> 16] or { a, a }
    banks[a >> 16] = { math.min(a, b[1]), math.max(a, b[2]) }
  end
  for _, b in pairs(banks) do
    L.on_read(b[1], b[2], function(a)
      if new[a] then
        new[a] = nil
        L.log(string.format("TEXT %X f%d", a, L.frame))
      end
    end)
  end
end

-- No SCENE, WIN=1 or LOSE=1: end every race of a normal game (any driver kinds) after a second
-- The finale (chapters 0E-11) is only lost when a Black Brother (driver 5 or 6) comes first.
local function playtest()
  while true do
    till(in_race)
    race(WIN and FIRST or peek(CHAPTER) >= 0x0E and peek(CHAPTER) <= 0x11 and { 5, 1, 2, 3, 0, 4 } or LAST)
  end
end

local co = (SCENE and SCENE ~= "" and coroutine.create(run)) or ((WIN or LOSE) and coroutine.create(playtest)) or nil
local done, last = SCENE == nil or SCENE == "", nil
L.on_frame(function(n)
  if co and coroutine.status(co) ~= "dead" then
    local ok, err = coroutine.resume(co)
    if not ok then error(err) end
    if coroutine.status(co) == "dead" then
      done = true
      L.log("WARP " .. SCENE .. " frame " .. n)
    end
  end
  if SCENE_FLAG then
    local ok = done and emu.read(SCENE_FLAG, MEM) == SCENE_VAL
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
