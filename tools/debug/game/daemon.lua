-- Runs in the game once a stage is up (served as event299). warp.lua prepends lib.lua, RUNS and POST().
MSG(1)
POST()
if RUNS then  -- report 2 while the scene's script runs, 3 once it has ended
  local seen
  while true do
    local on = C("LUA2", "ISRUN", RUNS)
    if on then seen = true end
    MSG(on and 2 or seen and 3 or 1)
    WAIT()
  end
end
