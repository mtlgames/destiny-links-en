-- In-game helpers, prepended to boot.lua and daemon.lua (each game script has its own globals).
function C(...) return be.com(...) end
function GAME(k, v) C("GAMECORE", "RAMSET", "DBRAMNAMEGAME", k, v) end
function ST(k, v) C("GAMECORE", "RAMSET", "DBRAMNAMESTAGE", k, v) end
function RAM(t, i, v) C("GAMECORE", "RAMSET", t, i, v) end
function QUEST(n, step) RAM("QUESTRAM", n - 1, step * 256) end  -- 99 = cleared; the low byte counts kills or items
function MSG(v) GAME("NEWGAMEDATE", v) end  -- a save field no script reads: warp.lua watches it
function WAIT(n) for i = 1, n or 1 do C("LUA2", "YIELD") end end
function DO(f, ...) return C("LUA2", "DOFILE", f, ...) end
function RUNWAIT(f, ...)
  local id = DO(f, ...)
  while C("LUA2", "ISRUN", id) do WAIT() end
end
function LOAD(...)
  C("SYSTEM", "FILELISTAPPENDLOAD", ...)
  while C("SYSTEM", "FILELISTISBUSY", 1) do WAIT() end
end
