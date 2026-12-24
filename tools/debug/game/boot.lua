-- Runs in the game in place of lua/menu/license.lua, the first script after corestart.lua: a new game without the
-- title or character creation, then a jump to STAGE. warp.lua prepends lib.lua, STAGE, DEMO, POS, LOOKS and PRE().
C("LINKS", "PLAY", "START")  -- also dates the new game, in the field MSG uses
MSG(1511506142)  -- the signature warp.lua finds the save data by
C("SYSTEM", "FILELISTLOAD", "system/backup.bxi")
while C("SYSTEM", "FILELISTISBUSY") do WAIT() end

-- A ship, a crew member who wants to join, and three friends in port: voyages and the ship's shops stop without them.
function SHIP()
  GAME("SHIPID", 12)
  GAME("CREWCOMING", 7)
  ST("NOWSHIPFRIENDID", 1)  -- whose ship we are on: our own
  for i = 1, 3 do
    C("GAMECORE", "RAMSET", "DBRAMNAMEFRIEND" .. i, "LOOKS", i + 1)
    C("GAMECORE", "RAMSET", "DBRAMNAMEFRIEND" .. i, "COLOR", 1)
    C("GAMECORE", "RAMSET", "DBRAMNAMEFRIEND" .. i, "SHIPID", i * 3)
    ST("INCOMINGNEW" .. i, true)
  end
end

-- Everything owned, seen, mapped and cleared, for the menu scenes.
function FILL()
  SHIP()
  for i = 0, 209 do RAM("WEAPON", i, 9) RAM("MAKEWEAPON", i, true) end
  for i = 0, 89 do RAM("ACCESSORY", i, 9) RAM("MAKEACCESSORY", i, true) end
  for i = 0, 7 do RAM("USEITEM", i, 9) RAM("MAKEUSEITEM", i, true) RAM("AMITY", i, 99) end
  WAIT()
  for i = 0, 381 do RAM("MATERIAL", i, 99) RAM("MAKEMATERIAL", i, true) end
  WAIT()
  for i = 0, 40 do RAM("KEYITEM", i, i ~= 10) end  -- key item 11 turns on hard mode
  for i = 0, 63 do RAM("MONSTER", i, 999) end
  for i = 0, 127 do RAM("MAPPING", i, true) end
  for i = 0, 119 do RAM("QUESTFLAG", i, true) QUEST(i + 1, 99) end
  WAIT()
  for i = 0, 199 do RAM("ACHIEVEMENTS", i, 1) end
end

-- Stress case: the longest player name, the most money, and of each kind only the items with the widest English names, so
-- that they are what the lists show. Class 6 can hold weapon 173.
function WIDE()
  SHIP()
  GAME("MONEY", 9999999)
  local function own(ram, n, list)  -- the game's Lua has no ipairs
    for i = 1, #list do
      RAM(ram, list[i] - 1, n)
      if ram ~= "KEYITEM" and ram ~= "MONSTER" then RAM("MAKE" .. ram, list[i] - 1, true) end
    end
    WAIT()
  end
  own("WEAPON", 9, { 6, 18, 63, 47, 105, 96, 130, 123, 173, 175, 198, 206 })
  own("ACCESSORY", 9, { 72, 76, 85, 30, 60, 53, 12, 17, 15 })
  own("USEITEM", 9, { 1, 2, 3, 4, 5, 6, 7, 8 })
  own("MATERIAL", 99, { 24, 37, 13, 73, 79, 102, 117, 159, 158, 164, 181, 288, 282, 324, 308, 146, 380 })
  own("KEYITEM", true, { 13, 35, 2, 37 })
  own("MONSTER", 999, { 53, 46, 54, 43 })
  RUNWAIT("lua/components/equipweaponproc.lua", 173)
  RUNWAIT("lua/components/equipaccessoryproc.lua", 72, 1)
  RUNWAIT("lua/components/equipaccessoryproc.lua", 30, 2)
  RUNWAIT("lua/components/equipaccessoryproc.lua", 12, 3)
  C("GAMECORE", "SETREPLACE", 1, 0, "\130\118\130\118\130\118\130\118\130\118\130\118\130\118\130\118")  -- 8 x W
  RUNWAIT("lua/components/setreplacemessage.lua")
end

GAME("LOOKS", LOOKS)
GAME("COLOR", 1)
GAME("MONEY", 1234567)
GAME("DEMOCHECKID", DEMO)
GAME("POSID", POS)
LOAD("database/dbitemdata.bxi", "database/dbskill.bxi")
local weapon = ({ 71, 1, 1, 176, 36, 141, 106, 176 })[LOOKS]
C("LINKS", "ITEM", "ADD", "WEAPON", weapon, 1)
RUNWAIT("lua/components/equipweaponproc.lua", weapon)
C("GAMECORE", "SETREPLACE", 1, 0, "\131e\131X\131g")
for i = 1, 5 do C("GAMECORE", "SETREPLACE", 1, i, "") end
RUNWAIT("lua/components/setreplacemessage.lua")
PRE()
GAME("STAGENO_TRG", STAGE)
MSG(1511506143)  -- STAGENO_TRG now holds the number of the stage we want
WAIT(10)
