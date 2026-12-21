# GC2Wiimote Classic Controller fix for RVLoader v2.1

# I AM NOT RESPONSIBLE FOR ANY DAMAGE.

Binary patch for the closed-source `bt.bin` module (Hiidra) in RVLoader v2.1
that makes the **Classic Controller** mode of GC2Wiimote actually work.

In v2.1, Classic mode was never implemented in `bt.bin`:

1. `SetExtension(2)` writes the wrong Classic extension ID
   (`00 00 01 20 10 10` instead of the valid `00 00 A4 20 01 01`), so no game
   recognizes the extension.
2. The extension report builder only handles None (0) and Nunchuk (1). For
   Classic (2) it returns without writing anything.
3. The Classic (CC) fields of the `wmemu/<ID>_map.conf` mapping are never
   read at all.

Wiimote and Wiimote+Nunchuk modes work fine; only Classic was broken.
See `gc2wiimote-classic-bug.md` for the full disassembly evidence and
`gc2wiimote-classic-fix.md` for the patch details (in Portuguese).

## Usage

You need Python 3 and your own original v2.1 `bt.bin`
(SHA-256 `1e8c732777859d35a6793c565befc0f10830ea22da989eb345dfd08e5b9fb8e7`).
The script aborts if the hash does not match.

```bash
python3 gc2wiimote-classic-fix.py bt.bin bt-classic-fix.bin
```

The script output (SHA-256
`fe4b52dec69a940c349184ca3e7303bc765e0fe39f95d8fe4ffd85ab76b89490`) is the
same `bt.bin` shipped in `RVLoader_v2.1-CC-Fixed.zip`. Earlier copies of the
zip (SHA-256 `f285926c…`) had the Classic Plus and HOME buttons swapped.

Then, on the USB drive:

1. Back up `rvloader/Hiidra/modules/bt.bin` (e.g. rename it to `bt.bin.orig`).
2. Copy the patched file there as `bt.bin`.
3. In RVLoader, for a game with Classic Controller support:
   B → Bluetooth = No, GC2Wiimote = Yes → Configure: extension = Classic,
   map everything, save with Start.
4. Launch the game and test.

To revert, restore the backup. Nothing is written to the NAND; this is
only a file on the USB drive.

The patched file is 512 bytes larger (23980 → 24492 bytes) because a code
cave had to be added at the end of the text segment. All original virtual
addresses are preserved. `--id-only` produces a same-size variant with only
the extension ID fixed (games recognize the extension, but buttons still
will not work — diagnostic only).

## Hardware test

- Validated in emulation (Unicorn) before release.
- **Confirmed on real hardware on 2026-12-17**: on a standard (unmodified
  hardware) Wii running RVLoader v2.1, a GameCube controller in Classic
  mode worked in COD after applying this patch.
- **Retested on real hardware on 2026-12-20** (Bluetooth = No,
  GC2Wiimote = Yes, extension = Classic):
  - **Super Smash Bros. Brawl:** the original build sent HOME for Classic
    Plus and Plus for Classic HOME. With the corrected build, Start mapped
    to Plus paused the game and Z+Start mapped to HOME opened the HOME Menu.
  - **Xenoblade Chronicles:** worked without issues.
  - **Monster Hunter Tri:** the controller was recognized and responded;
    not every button and stick was checked.
  - **The Last Story:** shows "Communications with the Wii Remote have
    been interrupted" with PADRead Auto or Bypass. Stock v2.1 fails the same
    way in Nunchuk mode, so this is not a regression from this patch.

## Known issues

- **Games that also read the GameCube pad** (e.g. Brawl) see the same pad
  twice: once as a native GameCube controller and once as the virtual
  Classic Controller. PADRead Redirect did not stop it. Turn GC2Wiimote off
  for those games.
- **HOME Menu cursor:** with the virtual Classic Controller, the cursor
  snaps back to the center of the screen when the stick is released. A
  real Classic Controller keeps the cursor in place unless a Wii Remote
  pointer is active, so the virtual Wii Remote pointer appears to take over
  on release. No gameplay impact was seen.
- **Mapping labels:** in the RVLoader GC2Wiimote screen, `CC R/L analog`
  is a full press of the L/R triggers, while `CC R/L digital` presses the
  L/R click **and** ZL/ZR together (the map has no separate ZL/ZR fields).
  The mapping also has to be set up separately for each game.

## Limitations

- Only Classic data format 0x01 (6 bytes); Classic Controller Pro formats
  0x02/0x03 are not handled.
- Analog triggers are all-or-nothing (0 or full).
- Player 2, tilt and MotionPlus remain unsupported, as in stock v2.1.

The patch script lets you build `bt.bin` from your own copy of v2.1; the
release zip includes the already-patched file.
