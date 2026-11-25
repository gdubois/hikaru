## 2026-11-21 (pass 5, main session) — static RE of 0x3C1E00 CONFIRMED DEAD, worker re-dispatched
- Corrected static search (full-absolute 0x08XXXXXX patterns + region scan with proper
  ROM base): ZERO instructions decode in 0x083C1E00-0x083C2000, zero absolute-address
  refs anywhere in the ROM (LE u32 byte search + Ghidra instruction-text search).
  Region is pure data (color table + HG descriptor + 4480B atlas). Mesen cannot hook CPU
  VRAM writes or DMA writes; BizHawk not available. The 0x3C1E00 atlas is UNREACHABLE
  via in-repo tools.
- Phase 6 worker (agent Phase6Graphics-2) re-dispatched with graphics.md + status notes:
  finish OBJ-drawn chrome labels on options/archive/multiplayer/setup screens. The
  atlas block is excluded from scope (unresolvable with these tools).

