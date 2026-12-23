-- In place of lua/stage/initkey.lua, the last script of a stage's start-up: the real one (served as event290), then ours.
be.com("LUA2", "DOFILE", "lua/eventbar/event290.lua")
while be.com("LUA2", "ISRUN", "lua/eventbar/event290.lua") do be.com("LUA2", "YIELD") end
be.com("LUA2", "DOFILE", "lua/eventbar/event299.lua")
