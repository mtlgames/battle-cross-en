-- How late does the vblank handler finish writing VRAM? Logs each new worst scanline after the text queue and the page
-- upload ($80:9092, right behind the JSL at $80:908E). Must stay below 261: later writes are lost.
--   emu.py ROM --script tools/debug/warp.lua --script tools/debug/vblank.lua --var "SCENE='passcode'" --frames 900
local worst, entry = 0, 0
L.on_exec(0x80908E, 0x80908E, function() entry = emu.getState()["ppu.scanline"] end)
L.on_exec(0x809092, 0x809092, function()
  local y = emu.getState()["ppu.scanline"]
  if y < 225 then y = y + 262 end -- ran into the next frame
  if y > worst then
    worst = y
    L.log(string.format("VBLANK f%d queue from line %d to %d", L.frame, entry, y))
  end
end)
