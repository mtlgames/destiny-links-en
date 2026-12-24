-- Debug warp: from a cold boot, run our own Lua inside the game's Lua VM and land on any scene (docs/re/debug.md).
--   emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='shop_weapon'" --frames 900 --sheet
-- No emulator hooks: at frame 1 it plants an ARM stub (tools/debug/stub.py) in the script loader that serves
-- game/*.lua as source text in place of the named scripts. Scenes: tools/debug/scenes.lua, listed in scenes.tsv.
--   --var "STAGE='BLOCK0101'"  any stage, no scene entry needed (names: tools/dbrec.py DBGAMECORELIST 2557)
--   --var DEMO=25   story step (DEMOCHECKID)      --var LOOKS=1..8   the player's class
--   --var "SETUP=[[FILL() QUEST(79, 1)]]"  extra source run before the jump: items, open quests
--   --var "RUN=[[lua source]]"  extra source run once the stage is up (helpers: game/lib.lua)
--   --var MASHA=20  press A every 20 frames once there (plays a demo through)
--   --var "THEN='6 a;30 -'"  more buttons once there, after the scene's own route
-- FLAG holds 1 while the scene is on screen; scene_states.py regen proves scenes by it.

local DIR = ROOT .. "tools/debug/"
local HOOK, STUB, TABLE, TEXT, LIMIT = 0x0202DF04, 0x023FE000, 0x023FE100, 0x023FA000, 0x023FDFF0
local FLAG = 0x023FE1F0
local CODE = { 0xe92d00f0, 0xe59f4054, 0xe4945004, 0xe3550000, 0x0a00000f, 0xe4946004, 0xe4947004, 0xe1a0c003,
  0xe52d8004, 0xe4d58001, 0xe4dce001, 0xe158000e, 0x1a000005, 0xe3580000, 0x1afffff9, 0xe49d8004, 0xe1a01006,
  0xe1a02007, 0xea000001, 0xe49d8004, 0xeaffffec, 0xe8bd00f0, 0xe24dd008, 0xeaf0bfa9, 0x023fe100 }
local MAGIC = 1511506142  -- boot.lua's message while it sets up; MAGIC + 1 once the target stage is chosen
local STAGENO, STAGENO_TRG, MESSAGE = 4, 12, 28  -- offsets of those fields in the DBRAMNAMEGAME record

local function readfile(p)
  local f = assert(io.open(p, "rb"))
  local s = f:read("*a")
  f:close()
  return s
end
local function source(p) return (readfile(DIR .. "game/" .. p):gsub("%-%-[^\n]*", "")) .. "\n" end

local scene
if VIEW then  -- tools/debug/strings.py: a Lua file setting FILE and IDS
  scene = { stage = STAGE or "BLOCK0190", post = "HOLD=" .. (HOLD or 2) .. " " .. readfile(ROOT .. VIEW) .. " " .. source("viewer.lua") }
elseif STAGE then scene = { stage = STAGE }
elseif SCENE and SCENE ~= "" then
  scene = dofile(DIR .. "scenes.lua")[SCENE] or error("warp.lua: no scene " .. SCENE)
end

local at, entry = TEXT, TABLE
local function put(s)  -- NUL-ended, word-aligned
  local p = at
  at = at + #s + 4 - #s % 4
  if at > LIMIT then error("warp.lua: the in-game scripts are too long") end
  s = s .. string.rep("\0", at - p - #s)
  for i = 1, #s, 4 do
    local a, b, c, d = s:byte(i, i + 3)
    memory.writedword(p + i - 1, a + b * 256 + c * 65536 + d * 16777216)
  end
  return p
end
local function serve(name, data)
  memory.writedword(entry, put(name))
  memory.writedword(entry + 4, put(data))
  memory.writedword(entry + 8, #data)
  memory.writedword(entry + 12, 0)
  entry = entry + 12
end

local function q(v) return type(v) == "string" and string.format("%q", v) or tostring(v) end

local function plant()
  if memory.readdword(HOOK) ~= 0xE24DD008 then error("warp.lua: the script loader has moved") end
  local lib = source("lib.lua")
  serve("lua/menu/license.lua", lib .. string.format("STAGE=%s DEMO=%s POS=%s LOOKS=%s ", q(scene.stage),
    q(DEMO or scene.demo or 60), q(scene.pos or 1), q(LOOKS or scene.looks or 1)) ..
    "function PRE() " .. (scene.pre or "") .. "\n" .. (SETUP or "") .. "\nend " .. source("boot.lua"))
  serve("lua/stage/initkey.lua", source("initkey.lua"))
  serve("lua/eventbar/event290.lua", readfile(ROOT .. "work/unpacked/brp/3336_c189e274.bin"))  -- the real initkey.lua
  serve("lua/eventbar/event299.lua", lib .. "RUNS=" .. q(scene.runs) .. " function POST() " .. (scene.post or "") ..
    "\n" .. (RUN or "") .. "\nend " .. source("daemon.lua"))
  if scene.serve then serve("lua/menu/" .. scene.serve, source(scene.serve)) end
  for i, w in ipairs(CODE) do memory.writedword(STUB + 4 * i - 4, w) end
  memory.writedword(FLAG, 0)
  memory.writedword(HOOK, 0xEA0F403D)
end

local function find_game()  -- the save data is on the heap, so find it by boot.lua's signature
  for a = 0x021C0000, 0x02240000, 4 do
    if memory.readdword(a) == MAGIC then return a - MESSAGE end
  end
end

local function route()
  for step in ((scene.route or "") .. ";" .. (THEN or "")):gmatch("[^;]+") do
    local n, spec = step:match("^%s*(%d+)%s+(%S+)%s*$")
    if not n then error("warp.lua: bad route step " .. step) end
    L.press(spec, tonumber(n))
  end
  MASH = MASHA or scene.mash or MASH
end

local game, target, there, last
WARP = {}  -- for other scripts: WARP.msg is the in-game script's last message
L.on_frame(function(n)
  if not scene then return end
  if n == 1 then plant() end
  if not game and n >= 64 and n % 4 == 0 then
    game = find_game()
    if not game and n > 400 then error("warp.lua: boot.lua never started") end
  end
  local ok = false
  if game then
    local msg, now = memory.readdword(game + MESSAGE), memory.readdword(game + STAGENO)
    if VIEW and msg ~= WARP.msg then
      if msg >= 0x40000000 and msg < MAGIC then
        local id, page = math.floor(msg / 64) % 0x10000, msg % 64
        L.log(string.format("TEXT %x page %d frame %d", id, page, n))
        L.shot(string.format("t%04x_%d.png", id, page))
      elseif msg == 1 and WARP.msg and WARP.msg >= 0x40000000 and WARP.msg < MAGIC then L.stop() end
    end
    WARP.msg = msg
    if msg == MAGIC + 1 and not target then target = memory.readdword(game + STAGENO_TRG) end
    local field = scene.stage:sub(1, 5) == "BLOCK" and not scene.own
    if target and not there and now == target and (not field or msg < 4) then
      there = n
      L.log("WARP " .. scene.stage .. " frame " .. n)
      route()
    end
    ok = there and L.route_done() and now == target and (not field or msg == (scene.runs and 2 or 1)) or false
  end
  if ok ~= last then
    memory.writebyte(FLAG, ok and 1 or 0)
    L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or scene.stage) .. " frame " .. n .. " msg " .. tostring(WARP.msg))
    last = ok
  end
end)
