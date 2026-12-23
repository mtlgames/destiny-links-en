-- Logs text ids the game looks up, once per run: "ID <hex> frame <n>". Exec hooks under JIT can miss calls, so a
-- missing id proves nothing. Hook: the lookup at arm9 0x02066D50 (r1 = id); docs/re/text.md.
local seen = {}
L.on_exec(0x02066D50, function()
  local id = memory.getregister("arm9.r1") % 0x10000
  if not seen[id] then
    seen[id] = true
    L.log(string.format("ID %04X frame %d", id, L.frame))
  end
end)
