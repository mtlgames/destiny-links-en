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
