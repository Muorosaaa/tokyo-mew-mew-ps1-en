# Tokyo Mew Mew English polish review

2026-12-13 · ChatGPT/Codex · Source `20fbe98` · All proposals pending

Targeted review of the current source, including the consistency edits after v1.5. Screened the 5,294 dialogue rows from `work/script/dump.py` for wording patterns and read selected exchanges with their Japanese. This is a spot check across the script. Full independent chapter coverage, movies, guidebooks and remaining UI are still pending. Use [the glossary](../glossary.md) and [recorded decisions](decisions.md), including Mint's “Naturally” and “Whatever do you mean？” register. Earlier votes stand until a new choice is made.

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
