# Project QA notes

- 2026-12-13 · emulator-qa.md · Supply an explicit frame count with the PS1 smoke test. The installed emu.py requires a route or frames even with --smoke. A normal new game with tools/debug/warp.py's route and 150-frame Circle intervals reaches the first airport exchange by frame 7350.
- 2026-12-13 · emulator-qa.md · The local --lines preview can retain the preceding speaker's face behind narration. Start a fresh batch with narration first to check the text without the old portrait.
- 2026-12-13 · hardware.md · Pass the built and original CUE files to hwcheck.py for this two-track MODE2/2352 dump. A bare Track 1 BIN lost the track layout and failed ISO9660 detection.
