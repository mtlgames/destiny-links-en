-- String viewer: POST() of the "strings" scene. warp.lua prepends FILE (the .bxi list that holds the ids, or nil), IDS
-- ({first, last, first, last, ...}), MENU and HOLD. The game's Lua has no string library. Shows every page of every id in the dialogue box through the game's
-- own lookup, and reports each as 0x40000000 + id * 64 + page once it is drawn.
RUNWAIT("lua/components/interfacedemostart.lua")
if MENU then  -- FILE is a menu's: menus reuse the field display's layout names, and a repeated name hangs
  C("SYSTEM", "FILELISTREMOVE", "interface/interfacecommon.bxi")
  WAIT(2)
end
if FILE ~= "menu/shopcrewcontract.bxi" then LOAD("interface/talkwin.bxi") end  -- that menu brings its own copy
if FILE then LOAD(FILE) end
C("VRAM", "TRANS", "MESSWIN", "TALKWIN_ONCE")
C("FONT", "CLEARNCGSET", "TALKTEXT", "TALKWINMESSCLS")
C("FONT", "CLEARNCGSET", "TALKNAMETEXT", "TALKWINNAMECLS")
C("GUI", "ACTION", "TALKWIN", "MESSWIN")
while C("GUI", "ISBUSY", "MESSWIN") do WAIT() end
WAIT(60)  -- the scene is still fading in, and the box's own tiles arrive late
for i = 1, #IDS, 2 do
  for id = IDS[i], IDS[i + 1] do
    for page = 1, C("MESS", "GETPAGECOUNT", id) or 0 do
      local text, lines = C("MESS", "GETMESSAGE", id, page)
      if text then
        local y = lines < 4 and (lines - 3) * -8 or 0
        for part = 0, lines < 4 and 0 or 1 do  -- the box holds 3 lines: letters (5) show the rest as page + 32
          C("FONT", "SET", "TALKTEXT", text, 1, 0, "ALIGN", "CENTER", "OFFSETY", part == 0 and y or (lines - 3) * -16)
          WAIT(3)
          MSG(1073741824 + id * 64 + page + part * 32)
          WAIT(HOLD)
        end
      end
    end
  end
end
MSG(1)
