# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

Commands in these writeups cite the old pass-prefixed tool names (`p6_gfx`, `p12_tiles`,
`p16_io`, `p24_box`, …). `tools/README.md` maps every one to its current name - check the
name exists before running a copied command.

| File | Covers | State |
|---|---|---|
| <text.md> | <encoding, control codes, pointer tables> | <verified / partly guessed> |
