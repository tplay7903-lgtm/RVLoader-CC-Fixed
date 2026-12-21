# Teste em hardware real — 2026-12-17

- **Aparelho:** Wii comum (hardware original, já com RVLoader v2.1 instalado)
- **Patch:** `bt-classic-fix.bin` (24.492 bytes, SHA-256
  `f285926cf36f427067e011f214a23ac84abb7fe3002ffe60f0863b720e8b11d4`),
  gerado pelo script `gc2wiimote-classic-fix.py` a partir do `bt.bin`
  original da v2.1, substituindo `rvloader/Hiidra/modules/bt.bin` no USB
  (com backup do original).
- **Resultado:** o modo Classic Controller do GC2Wiimote funcionou no
  hardware real. O jogo COD, que antes não reconhecia a extensão Classic
  em nenhum teste, respondeu ao controle de GameCube mapeado como Classic
  Controller.
- **Antes do patch:** Wiimote e Wiimote+Nunchuk funcionavam normalmente;
  só o Classic não era reconhecido em jogo nenhum, mesmo com o mapeamento
  completo salvo com Start e Bluetooth = No.

Confirmação do Hyuk na conversa em 2026-12-17: "O COD TA FUNCIONANDO 😭"

# Hardware retest (2026-12-20)

- **Patch:** Build B (Plus/HOME corrected), SHA-256
  `fe4b52dec69a940c349184ca3e7303bc765e0fe39f95d8fe4ffd85ab76b89490`,
  compared with the original patch above (Build A). Bluetooth = No,
  GC2Wiimote = Yes, extension = Classic.
- **Super Smash Bros. Brawl:** On Build A, Start (mapped to Plus) opened
  the HOME Menu, and Z+Start (mapped to HOME) acted as Plus. On Build B,
  Start paused the game and Z+Start opened the HOME Menu. The same pad
  appeared as both a native GameCube controller and a virtual Classic
  Controller, even with PADRead set to Redirect.
- **Xenoblade Chronicles:** No controller issues observed.
- **Monster Hunter Tri:** Controls appeared to respond, but Start had no
  visible effect on the screen tested. Full mapping verification is pending.
- **The Last Story:** Wii Remote communication failed with PADRead set to
  Auto or Bypass. Stock v2.1 also failed in Nunchuk mode, so the disconnect
  was not specific to the Classic patch.
- **HOME Menu:** The virtual controller cursor snapped to center on stick
  release. A real Classic Controller's cursor stayed in place with the
  Wii Remote pointer inactive. No snap-back was seen during Brawl gameplay.
