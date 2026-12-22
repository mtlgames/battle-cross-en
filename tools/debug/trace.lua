-- Log every change of the game's screen-state bytes. emu.py ... --script tools/debug/trace.lua
--   --var "TRACE={'1C29','1C23'}" picks the bytes (hex, bank $7E); shots every --shot-every as usual.
local W = TRACE or { "1C29", "1C2F", "1C2E", "1C30", "1C31", "1C32", "1C3F", "1B69", "1B6B", "1B6D", "1B6E", "1B05", "1B07",
  "1C7A", "06BA", "06BE", "071A" }
local old = {}
L.on_frame(function(n)
  local out = {}
  for i, h in ipairs(W) do
    local v = emu.read(0x7E0000 + tonumber(h, 16), emu.memType.snesMemory)
    if v ~= old[i] then
      out[#out + 1] = string.format("%s=%02X", h, v)
      old[i] = v
    end
  end
  if #out > 0 then L.log("TRACE " .. n .. " " .. table.concat(out, " ")) end
end)
