-- Scene table for warp.lua. Fields: stage (DBGAMECORELIST name), demo (story step DEMOCHECKID, default 60), pos (spawn
-- point = trigger zone number), looks (class 1-8), pre / post (in-game Lua before the jump / once the stage is up),
-- runs (the scene counts as reached only while this game script runs), route (buttons once there), mash (press A
-- every N frames). A new scene also needs a line in scenes.tsv.
local S = {}

-- Story demos: script, stage, trigger zone, story step it expects.
for _, d in ipairs {
  { "1911demo", "1911", 636, 0 }, { "1912demo", "1912", 649, 5 }, { "0990demo", "0990", 648, 10 },
  { "0991demo", "0991", 661, 0 }, { "0193demo", "0193", 657, 22 },
  { "actionmenuexplain", "0112", 677, 25 }, { "0190demo", "0190", 158, 40, "QUEST(4, 1)" }, { "1913demo", "1913", 691, 45 },
  { "0293demo", "0293", 979, 50 }, { "0281demo", "0281", 976, 60 }, { "0294demo", "0294", 982, 62 },
  { "0393demo", "0393", 995, 65 }, { "0381demo", "0381", 985, 75 }, { "0383demo", "0383", 998, 77 },
  { "0493demo", "0493", 1002, 80 }, { "0494demo", "0494", 1005, 90 }, { "0593demo", "0593", 990, 95 },
  { "0594demo", "0594", 993, 105 }, { "0693demo", "0693", 1011, 110 }, { "0681demo", "0681", 1008, 120 },
  { "0893demo", "0893", 1030, 122 }, { "0694demo", "0694", 1014, 125 }, { "0793demo", "0793", 1021, 130 },
  { "0897demo", "0897", 1106, 140 }, { "0881demo", "0896", 1027, 143 }, { "0883demo", "0883", 1060, 143 },
  { "0794demo", "0794", 1024, 143 }, { "0795demo", "0795", 1058, 143 }, { "0894demo", "0894", 1057, 143 },
  { "0695demo", "0695", 1053, 143 }, { "0595demo", "0595", 1052, 143 }, { "0495demo", "0495", 1051, 143 },
  { "0394demo", "0394", 1050, 143 }, { "0295demo", "0295", 1049, 143 }, { "0194demo", "0194", 1056, 143 },
  { "0895demo", "0895", 1059, 143 },
} do
  S["demo_" .. d[1]:gsub("demo$", "")] = { stage = "BLOCK" .. d[2], pos = d[3], demo = d[4],
    pre = d[5], runs = "lua/demo/" .. d[1] .. ".lua", mash = 24 }
end

-- Notices on the event bar: ship finished, gathering, enemies, hired crew.
for name, id in pairs { bar_ship = 6, bar_search = 10, bar_enemy = 11, bar_crew = 24 } do
  S[name] = { stage = "BLOCK0112", pos = 677, post = "WAIT(60) C('LINKS', 'EVENTBAR', 'ENTRY', " .. id .. ")" }
end

-- Boss fights: the entrance with its name card, then the fight. Some want a quest at a given step.
for _, b in ipairs {
  { "01", "0108", 581, 60, 4, 1 }, { "02", "0208", 1032, 75, 44, 2 }, { "03", "0308", 1033, 90, 56, 2 },
  { "14", "0407", 1034, 105, 69, 1 }, { "04", "0415", 1092, 105 }, { "05", "0508", 1035, 120, 84, 1 },
  { "26", "0611", 1038, 135, 97, 2 }, { "16", "0616", 1084, 135 }, { "06", "0617", 1085, 135 },
  { "07", "0701", 1036, 142, 119, 7 }, { "28", "0816", 1037, 143, 108, 99 }, { "18", "0821", 773, 143 },
  { "08", "0822", 775, 143 },
} do
  S["boss_" .. b[1]] = { stage = "BLOCK" .. b[2], pos = b[3], demo = b[4], runs = "lua/demo/boss" .. b[1] .. "in.lua",
    pre = "ST('ISBOSSPOP', true) " .. (b[5] and "QUEST(" .. b[5] .. "," .. b[6] .. ")" or "") }
end

-- Shops, counters and other screens that are stages of their own.
for name, stage in pairs {
  shop_weapon = "SHOPWEAPON", shop_weapon1h = "SHOPWEAPON1H", shop_weapon2h = "SHOPWEAPON2H",
  shop_weapongun = "SHOPWEAPONGUN", shop_weaponche = "SHOPWEAPONCHE", shop_weaponmed = "SHOPWEAPONMED",
  shop_weaponsco = "SHOPWEAPONSCO", shop_accessory = "SHOPACCESSORY", shop_accessory1 = "SHOPACCESSORY1",
  shop_accessory2 = "SHOPACCESSORY2", shop_accessory3 = "SHOPACCESSORY3", shop_useitem = "SHOPUSEITEM",
  shop_material = "SHOPMATERIAL", shop_buildship = "SHOPBUILDSHIP", shop_information = "SHOPINFOMATION",
  shop_crew = "SHOPCREWCONTRACT", shop_game = "SHOPGAME", shop_lottery = "SHOPLOTTERY",
  shop_network = "SHOPNETWORK", shop_message = "SHOPMESSAGEINPUT", shop_scoreboard = "SHOPSCOREBOARD",
  shop_looks = "SHOPLOOKSCHANGE", incoming_ship = "INCOMINGSHIPDEMO", title = "TITLE", movie = "MOVIE",
  charamake = "CHARACTERMAKE", staffroll = "STAFFROLL", error_backup = "ERRORBACKUP",
  error_wireless = "ERRORWIRELESS", error_wifi = "ERRORWIFI", wifi_setup = "WIFICONNECTION",
} do
  S[name] = { stage = stage, demo = 142, pre = "FILL() ST('STAGENO_OLD', 'BLOCK0190')" }
end

S.error_wifi.serve = "errorwifi.lua"  -- game/errorwifi.lua stands in for the menu script of that name

-- Sea voyages: maps that are one cutscene script and never start daemon.lua (own).
S.voyage_first = { stage = "BLOCK0198 ", demo = 0, own = true }  -- the trailing space is in the game's stage list
for a = 1, 8 do 
  S["voyage" .. a] = { stage = "BLOCK0" .. a .. "99", demo = 142, own = true, pre = "SHIP() GAME('NOWAREA', " .. a .. ")" }
end
for a, step in pairs { [2] = 55, [3] = 70, [4] = 85, [5] = 100, [6] = 115, [7] = 135, [8] = 70 } do
  S["landing" .. a] = { stage = "BLOCK0" .. a .. "82", demo = step, own = true }
end

-- The pause menu's pages, from a town.
for i, page in ipairs { "menu1status", "menu2warehouse", "menu3quest", "menu4monster", "menu5achieve", "menu6worldmap" } do
  S[page] = { stage = "BLOCK0190", demo = 142, pre = "FILL()", runs = "lua/menu/" .. page .. ".lua",
    route = "60 -;6 start;90 -;" .. ("6 down;24 -;"):rep(i - 1) .. "6 a;150 -" }
end

-- Text windows of a stage: a talk with the player's choices after it, and a quest letter on both papers (the first
-- argument, the icon, picks the paper: 2, 4 and 6 are brown).
S.talk_choice = { stage = "BLOCK0280", demo = 142, runs = "lua/components/talkproc.lua", route = "90 -;6 a;60 -;6 a;60 -;6 a;60 -",
  post = "WAIT(30) DO('lua/components/talkproc.lua', 'NPC021', 1107, 3281, 0)" }  -- any villager who is not a shop
for name, icon in pairs { letter_white = 1, letter_brown = 2 } do
  S[name] = { stage = "BLOCK0190", demo = 142, runs = "lua/components/eventview.lua",
    post = "WAIT(30) DO('lua/components/eventview.lua', 1, " .. icon .. ", 82, 83, 84)" }  -- DBEVENTBAR row 3
end

-- The list of hired fighters to call in a dungeon.
S.crew_call = { stage = "BLOCK0101", demo = 142, runs = "lua/components/mercenarycall.lua",
  post = "WAIT(90) for i = 1, 4 do ST('MERCENARYLOOKS' .. i, i) ST('MERCENARYARM' .. i, i) ST('MERCENARYMESS' .. i, 10114 + i) " ..
    "ST('MERCENARYEXPLAIN' .. i, 10151 + i) end DO('lua/components/mercenarycall.lua')" }

-- Stress cases: the same screens with the widest names and the largest numbers (WIDE in boot.lua). tools/debug/stress_routes.tsv
-- walks through them.
-- demo_1913 has the line that is full to the pixel with an 8-letter name (text 1283).
for _, name in ipairs { "menu1status", "menu2warehouse", "menu3quest", "menu4monster", "shop_weapon", "shop_accessory", "shop_material", "shop_useitem", "demo_1913" } do
  local s = {}
  for k, v in pairs(S[name]) do s[k] = v end
  s.pre, s.looks = "WIDE() ST('STAGENO_OLD', 'BLOCK0190')", 6
  S["stress_" .. name] = s
end

-- Shop screens that need something to have happened: a winning lottery ticket (five numbers, six bits each), a cleared
-- challenge, crew members who lower prices or raise the odds (one, two and three stars).
for name, v in pairs {
  flow_lottery_win = { "shop_lottery", "GAME('LOTTERYBUYNO', 1) GAME('LOTTERYCHOICE', 17314053) GAME('LOTTERYHIT', 17314053)" },
  flow_lottery_two = { "shop_lottery", "GAME('LOTTERYBUYNO', 1) GAME('LOTTERYCHOICE', 17314053) GAME('LOTTERYHIT', 17318154)" },
  flow_challenge_won = { "shop_game", "GAME('GAMEID', 1) GAME('GAMECLEAR', 1)" },
  flow_odds1 = { "shop_information", "GAME('CREW1', 21)" },
  flow_odds2 = { "shop_information", "GAME('CREW1', 22)" },
  flow_odds3 = { "shop_information", "GAME('CREW1', 21) GAME('CREW2', 22) GAME('CREW3', 22)" },
  flow_sale1 = { "shop_accessory", "GAME('CREW1', 23)" },
  flow_sale2 = { "shop_accessory", "GAME('CREW1', 24)" },
  flow_sale3 = { "shop_accessory", "GAME('CREW1', 23) GAME('CREW2', 24) GAME('CREW3', 24) GAME('CREW4', 19) GAME('CREW5', 20)" },
  flow_crew_poor = { "shop_crew", "GAME('MONEY', 1)" },
  flow_crew_full = { "shop_crew", "GAME('CREW1', 1) GAME('CREW2', 2) GAME('CREW3', 3) GAME('CREW4', 4)" },
  flow_shipsale = { "shop_buildship", "GAME('CREW1', 13) GAME('CREW2', 14) GAME('CREW3', 14)" },
} do
  local s = {}
  for k, w in pairs(S[v[1]]) do s[k] = w end
  s.pre = s.pre .. " " .. v[2]
  S[name] = s
end

-- Every crew member for hire: the string viewer draws their lines in a broken box.
for i = 1, 42 do
  local s = {}
  for k, w in pairs(S.shop_crew) do s[k] = w end
  s.pre = s.pre .. " GAME('CREWCOMING', " .. i .. ")"
  S["flow_crew" .. i] = s
end

-- What the shopkeepers in town say while a request or a lottery is running (TALKCOMMON), in the talk window: the string viewer's stays shut.
for name, id in pairs { flow_talk_info = 0x2A5C, flow_talk_lottery = 0x2BB8, flow_talk_common = 0x2D81 } do
  S[name] = { stage = "BLOCK0280", demo = 142, runs = "lua/components/talkproc.lua",
    post = "WAIT(30) DO('lua/components/talkproc.lua', 'NPC021', 1107, " .. id .. ", 0)" }
end

-- What happens between menus in a dungeon: an item picked up (kind 0-3, record), the pause sign, going home, a defeat.
S.item_get = { stage = "BLOCK0101", demo = 142,
  post = "WAIT(90) LOAD('database/dbitemdata.bxi') DO('lua/components/itemget.lua', 'PLAYER1', 1, 71)" }
S.pause = { stage = "BLOCK0101", demo = 142, runs = "lua/menu/menupause.lua",
  post = "WAIT(60) DO('lua/menu/menupause.lua')" }  -- START there opens the main menu; no script we have starts this one
S.go_home = { stage = "BLOCK0101", demo = 142, pre = "FILL()", runs = "lua/menu/menu7backtohome.lua",
  route = "90 -;6 start;90 -;" .. ("6 down;24 -;"):rep(4) .. "6 a;90 -" }
S.defeat = { stage = "BLOCK0101", demo = 142, mash = 40,
  post = "WAIT(90) C('LINKS', 'CHARACTER', 'STATUS', 'SET', 'PLAYER1', 'NOWHP', 0) C('LINKS', 'CHARACTER', 'DAMAGE', 'PLAYER1', 'DEAD', 0)" }

-- One town and one dungeon map per area.
for a = 1, 8 do
  S["town" .. a] = { stage = "BLOCK0" .. a .. "90", demo = 142 }
  S["field" .. a] = { stage = "BLOCK0" .. a .. "01", demo = 142 }
end

return S
