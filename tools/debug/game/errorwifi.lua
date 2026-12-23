-- In place of lua/menu/errorwifi.lua, for the error_wifi scene: the original minus its WIFI calls, which never return
-- without a live connection. Same data, calls and string ids, with a made-up error code.
local c = be.com
c("VRAM", "MASTERBRIGHT", -16)
c("SYSTEM", "FILELISTLOAD", "menu/error.bxi")
while c("SYSTEM", "FILELISTISBUSY") do c("LUA2", "YIELD") end
c("VRAM", "DATASET", "VRM_ERROR")
c("VRAM", "TRANS", "BG_A", "BG_A_ONCE")
c("VRAM", "TRANS", "BG_B", "BG_B_ONCE")
c("VRAM", "TRANS", "BG_A", 0, "BG_A_16_ONCE")
c("VRAM", "TRANS", "BG_B", 0, "BG_B_16_ONCE")
c("FONT", "CLEAR", "ERRORTEXT")
c("FONT", "CLEAR", "FONTCLEAR_A")
c("GUI", "MAKE")
c("GUI", "ACTION", "OPEN", "BG", "FONTAREA_A")
c("VRAM", "MASTERBRIGHT", 0)
c("VRAM", "DISPPLANE", "ON")
local code = c("MESS", "GETMESSAGE", 10794, 1)
local mess, line = c("MESS", "GETMESSAGE", 10784, 1)
c("FONT", "SET", "ERRORTEXT", code .. "\129@" .. 52100 .. "\n" .. mess, 2, 0, "OFFSETY", (line - 4) * -8)
while true do c("LUA2", "YIELD") end
