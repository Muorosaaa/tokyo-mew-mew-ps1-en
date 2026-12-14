# Project QA notes

- 2026-12-14 · Repacking neighbouring script lines must start from the original bytes and never touch a neighbour twice from old positions. One lost box command hung the game for three releases while width checks, codec round trips and smoke tests all passed. After a rebuild, walk every entry and require each original command after each line (`patcher.verify`).
- 2026-12-14 · Find box-width code that steps through a string two bytes at a time. It works by luck for English names of even length and runs into the next string for odd ones.
- 2026-12-14 · A save from before the event is needed to see a "first time" box again. The animal log is in the card's system data, so an older save slot on a newer card does not show it.

- 2026-12-13 · D_SYSTEM 85 can hang on the Strolling Woods exit with the optimal parse even at the correct slot size and peak lead. Keep the tested greedy parse. Verify an actual transition and a menu input. DuckStation's uncompressed save state at the exit can select other banners by changing the single instruction at 0x800AAC2C in a disposable copy to load the desired entry ID into a2. Keep the executable and the release disc untouched during this test.

- 2026-12-13 · Battle help displays two lines even when the EXE width check accepts three. Hold Special open and verify the last word. The slot 02 route can also walk Ichigo behind trees without triggering a random battle. Walk back up before diagnosing a hang. Waiting 601 frames instead of 600 after load reached battle on v1.7.
- 2026-12-13 · D_SYSTEM 84 fits its 1,420-byte slot at the original lead with an eight-candidate LZ search. The default optimal parse needed one more byte. Verify both banner copies after compression.

- 2026-12-13 · emulator-qa.md · Supply an explicit frame count with the PS1 smoke test. The installed emu.py requires a route or frames even with --smoke. A normal new game with tools/debug/warp.py's route and 150-frame Circle intervals reaches the first airport exchange by frame 7350.
- 2026-12-13 · emulator-qa.md · The local --lines preview can retain the preceding speaker's face behind narration. Start a fresh batch with narration first to check the text without the old portrait.
- 2026-12-13 · hardware.md · Pass the built and original CUE files to hwcheck.py for this two-track MODE2/2352 dump. A bare Track 1 BIN lost the track layout and failed ISO9660 detection.
- 2026-12-14 · emulator-qa.md · A DuckStation savestate names its disc and loading it switches back to that disc, whatever was booted. The fixed build seemed to hang because the old image was running. Compare the script in RAM with build/ before judging a fix from a state, or retarget the state with tools/debug/dsstate.py.
