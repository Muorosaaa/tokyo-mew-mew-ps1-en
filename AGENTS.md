# Tokyo Mew Mew ~Tōjō Shin Mew Mew!~ (PS1, SLPM-87178) English translation

Skill: translate-retro-game, the extended copy (adds PS2, Switch, 3DS, Saturn, Dreamcast) from github.com/Muorosaaa/translate-retro-game-extended, loaded as the Claude Code plugin `translate-retro-game@retro-translation-extended` (enabled in .claude/settings.json; other agents: clone that repo, `<clone>/skills/translate-retro-game/SKILL.md`). `$SKILL` = `"$(python tools/skill.py)"` (bash and PowerShell); never paste a `plugins/cache/<hash>` path. Extended-platform notes: `$SKILL/../../EXTENDED.md`. Read its SKILL.md before ROM, text or QA work.

Skill changes go to github.com/Muorosaaa/translate-retro-game-extended only: edit the clone at `D:/Claude_Projects/Utilities/translate-retro-game-skill`, run the touched script's `--selftest`, commit and push to `origin master`, then `/plugin marketplace update retro-translation-extended`. Never edit the plugin copy under `~/.claude/plugins/` or keep a skill copy in this repo. Log the surprise in `docs/skill-gotchas.md`.

## Commands (run from repo root)
- Text build: `python -X utf8 tools/build.py` -> `build/D_SCE.BIN`, `build/SLPM_871.78` (seconds)
- Graphics build: `python -X utf8 tools/build_gfx.py [D_SYSTEM] [D_EFFECT] [D_UNIT]` -> `build/D_*.BIN` (slow: D_EFFECT ~20 min; run in background)
- Disc: `python -X utf8 tools/build_disc.py [--only FILE..]` -> `build/TokyoMewMew_en.cue/.bin` (needs `rom/*.cue` + `.bin`)
- Check: `python -X utf8 tools/check.py` (hashes, text build, codec round-trip, width lint; the pre-commit hook runs this)
- Smoke: `python -X utf8 "$(python tools/skill.py)/scripts/emu.py" build/TokyoMewMew_en.cue --out work/qa/smoke --smoke --mash-key circle`
- Warp (debug tool, cold boot, no save): `xvfb-run -a python -X utf8 tools/debug/warp.py SCENE` (`--list`, `--all`); scenes in `tools/debug/scenes.tsv`. Use it to reach any scene instead of asking the user for saves. To check how any dialogue line looks in its real box: `python -X utf8 tools/debug/warp.py --lines ROW,ROW,..` (sheet rows or ENTRY:LINE, about 8 per run; `boxes_NN.png` in the output folder). On Windows no xvfb-run is needed (PCSX-Redux in `tools/pcsx`).
- Playthrough (Windows, DuckStation in the background): `python -X utf8 tools/debug/dsplay.py start DUCKDIR GAME.chd OUTDIR`, then `tools/debug/dsnav.py DUCKDIR go:MAP | exit:MAP | event:HEX | talk:N | !` (walks by the map data, wins fights, RAM only; `--fair` off). Portable DuckStation and cards: `work/end/duck`, `work/play`. A savestate brings back the disc it was made on: check or change it with `tools/debug/dsstate.py`.
- User-side injector: `patch/patch.bat` + `patch/inject.py` (drops built files into their own Track 1 .bin)

## Paths
- Original disc files: `orig/` (gitignored; hashes in `orig.sha1`). Full dump for emulator QA: `rom/` (gitignored). Emulator: `tools/pcsx-redux/` via `fetch_emu.py pcsx`; BIOS via `fetch_emu.py psx-bios`.
- Translations: `tr/` (`eNNN.py` per script entry, `mem_*.py` translation memory, `blk_*`/`sys_*`/`inline_*`/`exe_script` for the EXE, `guide_en.py`/`animal_en.py` encyclopedias). Glossary: `glossary.md`. Formats: `docs/re/README.md`.
- Graphics jobs: `tools/g_*.py` (draw English into decoded images); packing: `tools/inplace.py` + `tools/lzlead.py`.

## Rulings
- Edit source files only with the file-edit tool. Many strings contain `{fcXXXX}`/`<xx>` codes and full-width punctuation (！？…「」); keep them.
- Every recompressed archive entry MUST go through the lead-limited packer (`build(..., leadlimit=True)`): the game decompresses in place, and a smaller stream that outruns the original freezes the game (Level Up hang). Entries that can't be packed safely are skipped and stay Japanese.
- Built files must keep their original size; entries are written in place at original offsets.
- Proofreading (user ruling, 2026-11-10): when the user suggests a rewrite, show draft wording first (each box line by line, fitted to the box, with A/B options where the Japanese allows more than one reading) and change `tr/` only after the user picks. Sheet rows refer to `TokyoMewMew_script_proofread.xlsx` (dialogue in script order; regenerate the row list with `work/script/dump.py`).
- Decisions with reasons: `docs/decisions.md`. Read it before asking the user anything.

## Git
- Private repo: github.com/Muorosaaa/tokyo-mew-mew-ps1-en (`origin`, branch `main`). Commit in this folder at the end of each session; the user pushes from Windows (`git push`), since Claude's GitHub link can't reach this private repo.
- Never commit game data: disc images, `orig/`, `dec/`, builds, BIOS and emulators stay out via `.gitignore`.

## Status
`docs/status.md`: done, next, open bugs. Update it at the end of every session.
