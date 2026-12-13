# Tokyo Mew Mew English polish review

## Full dialogue ballot · 2026-12-13

ChatGPT/Codex reviewed all 5,294 sheet rows against the Japanese in script order, using three read-only chapter reviewers for chapters 1–9 and the lead reviewer for 10–12 and consolidation. Source `6deb0aa` has the same game text as `20fbe98`. The [glossary](../glossary.md) and [approved voices and exceptions](decisions.md) apply, including Mint's formal register, Ringo's third person, the one-per-box limit on “na no da” and the later RDA ruling. No new voice policy. This round covers dialogue and choices on the script sheet. Separate EXE menus, graphics, movies and encyclopedias are outside this ballot.

| Chapter | Sheet rows read | Proposed rows |
|---|---|---:|
| 01 | 1–637 | 39 |
| 02 | 638–1171 | 43 |
| 03 | 1172–1642 | 37 |
| 04 | 1643–2101 | 33 |
| 05 | 2102–2561 | 27 |
| 06 | 2562–3013 | 27 |
| 07 | 3014–3485 | 19 |
| 08 | 3486–3935 | 34 |
| 09 | 3936–4237 | 21 |
| 10 | 4238–4730 | 47 |
| 11 | 4731–5205 | 46 |
| 12 | 5206–5294 | 11 |

267 voting cards cover 384 rows. The other 4,910 rows retain current wording. Matching Japanese, English and proposal share a vote. Different replies to identical Japanese can still have separate votes, e.g. Zakuro at 732, 1453 and 4903. Review paired changes together, especially 94/95, 3879/3880, 4201/4202, 4509/4510 and 4550/4551.

Local files under `work/polish_dec/` are `review.csv` (submitted decisions), `snapshot.json` (all original English), `proposals.tsv` (initial drafts) and `test.py` (isolated submission test). The adapter uses the shared skill's voting UI and project codec. The ballot is closed. Preserve this export and use a new directory for future reviews.

All drafts passed encoding, control code and width checks. The script allocator accepted them individually and together in memory. A separate test ballot saved decisions, comments and custom wording. The live page returned 384 checked rows over 12 chapters. Baseline `tools/check.py` passed. Only the seven earlier previews below were visually checked in-game this session.

Final outcome on 2026-12-13: all 384 occurrences approved with no changes or comments. Verified the browser, saved ballot and explicit user confirmation. Archived the submitted ballot and pre-change export under `work/v16/`. Compared every proposed string against the original ballot and every current line against the snapshot before applying. The fresh post-build export matched the expected 384 changes exactly, including every repeated copy, with zero skipped memory lines.

The v1.6 cold boot reached the opening scene in normal play, including Akasaka's revised row 6 at frame 7350. The debug previews covered 6, 83, 409, 1429, 2167, 3144, 4693, 204, 133 and 584. Row 409 was repeated first to avoid a stale portrait from a preceding dialogue box. These were sample checks. See [status](status.md) for packaging and verification.

## Earlier spot check · 2026-12-13

The initial spot check used source `20fbe98` including the consistency edits after v1.5. Its seven dialogue drafts are included in the full ballot above. The remaining notes concern separate menu and graphics work.

## Dialogue comparison sheet

Row numbers follow TokyoMewMew_script_proofread.xlsx. Each break in the draft is a line break in the game. Keep or accept each row individually.

| Row | Current | Draft | Reason |
|---|---|---|---|
| 1427 Mint | Come to think of it, Pudding<br>only had a small backpack.<br>Surely that's too little？ | All you brought was that tiny<br>backpack, Pudding？ Surely<br>you've packed too little. | Let Mint address Pudding directly when she hears Pudding brought only pajamas. |
| 1428 Ichigo | But aren't 3 huge<br>trunks too much？ | And you needed three<br>huge trunks？ | Turn Mint's question back on her. |
| 1429 Mint | At my level, one needs a<br>great many things. Not that<br>you'd understand, Ichigo. | A lady of my standing needs<br>a great many things. I doubt<br>you'd understand, Ichigo. | Mint's social standing is the joke. “Level” can sound like a battle stat. |
| 3144 Mashio | …Next won't miss. | …I won't miss. | Restore the speaker as the subject. 次は is implicit in the exchange. “I won't miss next time” overflows the entry. |
| 4688 Ichigo | Well, excuse me for not<br>suiting designer brands！ | Well, excuse me for not<br>looking good in designer<br>clothes！ | Ichigo hears Mint's gift as a slight about what she can pull off. |
| 4689 Mint | No need to feel ashamed.<br>Everyone has their own<br>“caliber,” after all. | No need to be embarrassed.<br>We all have our “limits,”<br>after all. | 器 allows a jab at Ichigo's stature or what she can handle. “Limits” is the sharper reading. Keep “caliber” for the more literal one. Ichigo immediately asks “That a dig？” |
| 4693 Mint | It seems my eye was<br>right after all. | I knew I'd picked well. | 見立て refers to Mint choosing the gift. The compliment doubles as a compliment to herself. |

## Menu comparison sheet

These are the initial review notes. The v1.7 ballot and the follow-up vote on Special supersede the drafts and pending tasks below. See [decisions](decisions.md) and [release checks](status.md).

| Where | Current | Draft |
|---|---|---|
| Switch | Swap with “Standby.” | Swap with a reserve member. |
| Items | Use an item, not attack. | Use an item instead<br>of attacking. |
| Wait | Do nothing.<br>But “Spirit” rises a bit. | Wait to gain a little “Spirit.” |
| Map description, destination list and location label | Ranger Woods | Ranger Forest |
| Map description in full | Ranger Woods. By the rangers'<br>cottage. It has rare plants. | Ranger Forest. Rare plants grow<br>in the woods just outside<br>the rangers' cottage. |
| Map description | Iceberg Lair.<br>A cave made all of ice.<br>Aim for the top floor！ | Iceberg Hideout.<br>A cave made entirely of ice.<br>Aim for the top floor！ |

The built graphics already say Reserve, Ranger Forest and Iceberg Hideout. Keep the narrow Ice Lair floor labels. The Items draft follows the adjacent Skills description.

## Artwork and verification

- First graphics candidate is D_SYSTEM 000, image 117. “Lettuce Midorikawa” is especially cramped next to Ichigo and Zakuro. Try hand-spacing the full name at the existing size and check the profile screen before deciding. No clipping confirmed.
- The boot warning's white lettering has a pale pink edge. A deeper rose outer edge could improve contrast while preserving the user's redraw. Lower priority. Keep the title, six day cards and Game Over art. The separate Japanese intro logo is intentional under the current ruling.
- Local evidence in `work/dec_review/` includes `labels.png` (12 UI images and 15 location banners decoded from the build), `shots/f002000.png` (boot) and `shots/boxes_00.png` (all seven drafts in PCSX-Redux using the opening backdrop). Also checked the release screenshots and existing day and Game Over sheets.
- Trial scene overrides passed build_sce with no skips. All menu drafts together passed build_exe in memory. Menu drafts still need live screen checks. Baseline tools/check.py passed. No patch, disc or translation edits.
- Next step after decisions is to apply selected rows only, rebuild and check the relevant screens. No new vote has been recorded.
