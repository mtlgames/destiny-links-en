-- Logs text ids the game looks up, once per run: "TEXT <hex> frame <n>", as textcover.py reads it. Exec hooks under JIT can miss calls, so a
-- missing id proves nothing. Hook: the lookup at arm9 0x02066D50 (r1 = id); docs/re/text.md.
local seen = {}
L.on_exec(0x02066D50, function()
  local id = memory.getregister("arm9.r1") % 0x10000
  if not seen[id] then
    seen[id] = true
    L.log(string.format("TEXT %04X frame %d", id, L.frame))
  elseif L.text then  -- humanqa.py only: a line shown again gets a fresh frame
    L.text(id)
  end
end)
