# Pass 111 (2026-12-08): person demonstratives - the referent decides the pronoun, not the Japanese

## What the user reported

Playtest on v0.7.3, five screenshots in `build/`: `this_person-player.ss0`,
`this_person-player_2-just like you.ss0`, `messy_options.ss0`, `remaining_jap_1.ss0`,
`remaining_jap_2.ss0`. The two dialogue shots are the classroom first-sighting scene:
row 125 (`Sai "Hikaru! This person... can see me?!`) and row 130 (`Perhaps this person has
special powers just like Hikaru.`). The options and tutorial shots are separate slices
(dispatched same day: OptionsPage, TutorialPanel).

## The referent question, settled from the screenshots

The `.ss0` files are PNG screenshots, not savestates (mGBA rejects them as states;
`file` says PNG). Shot 1 and shot 2 show one sprite - Sai - alone in the classroom, and
125 opens with the vocative ヒカル. So the addressee of both lines is Hikaru (the POV
character), and there is no second person on screen. That kills any rendering in which
"this person" is a third party: the referent is the addressee (125) or the speaker himself
(130, Sai's archaic self-musing - the only non-circular reading of この人…ヒカルのように).

`@NAME@` is a real player-name control string (docs/re/text.md:12), but no corpus row uses
it and the engine substitutes nowhere in this scene's rows, so the entered name is not a
way out of the referent question either. The user's proposed reading ("Hikaru! {player_name}
can see me" / "Maybe {player_name} has special powers, just like you") needs two people on
screen; the shots show one. Recorded because it was asked, not because it holds.

## Rules

gba-re-tools gained 18/19 from a parallel session on 2026-12-07 (never use the player's name
for you/your; third parties by given name). This pass's two rules rebase-renumbered to 20/21
after a content conflict in `TRANSLATION-RULES.md` (merge kept both sets, priority tier 8-21):

- **20** - people-referencing demonstratives (この人/あの人/こちら…) never surface as
  "this person"/"that person"/"this guy"; the referent is resolved directly.
- **21** - in address, second person beats names: the listener is "you" even when the line
  also names them or the compared thing is them.

## The scan

`tools/textreview.py` grew a `person` check (`\b(this|that)\s+(person|guy|man|woman|fellow|
individual)\b`), wired into the generic finding printer and covered by
`tests/test_textreview.py::test_person_demonstrative_fires_on_this_person_not_on_plain_nouns`.
Corpus hits: five rows (125, 130, 185, 225, 296).

## The five fixes (text/script.tsv, commit `5ea328b`)

| row | was | now | why |
|-----|-----|-----|-----|
| 125 | `Sai "Hikaru! This person...↓can see me?!` | `Sai "Hikaru! You...↓can see me?!` | addressee = Hikaru (rule 21) |
| 130 | `Perhaps this person has↓special powers just like↓Hikaru.` | `Maybe I have special powers↓just like↓you.` | この人 = speaker; JP's comparison target Hikaru = addressee = you (rules 20+21) |
| 185 | `Hikaru "Isn't that guy↓great.` | `Hikaru "Isn't Touya↓great.` | third party named in the next line ("He's my target") = Touya (rule 19) |
| 225 | `Tsutsui "Huh? Is this person↓joining the club?` | `Tsutsui "Huh? Are they↓joining the club?` | Tsutsui has not met the player; pronoun, no name (rule 20) |
| 296 | `Sai "This person does seem↓strong.` | `Sai "Kaga does seem↓strong.` | the line follows Kaga's brag and precedes his mock of the challenger; the subject is Kaga (rule 19) |

All five fit their row's `max_len` in place; no relocation (the free zone is 8 bytes at the
time of writing). Rebuild + `tools/check.py` green before the commit (342 passed / 6 skipped).

## Also landed this session

- `68d5337` wbfield tightened pointer predicate (table-run / scriptmap-slot / kifu-pointer
  contexts), 22-row audit frees 2 pointed rows; 541 widen / 198 region / 20 pointed.
- FreeRegion survey: free-region tool + top-10 table; chosen hook cave `0x087F1F04`
  (652 B, 4-aligned, 0 pointer words); kifu hooks named but not implemented - engine stays
  deferred (decision recorded in docs/status.md).

## Residual risk

Row 130's English changes who has the powers (Sai mirrors Hikaru) - the Japanese is circular
under any addressee-Hikaru reading and the screenshot shows no second speaker; if a future
playtest shot shows another person in that scene, revisit with the referent the shot proves.
Row 296's referent (Kaga vs the challenger) was argued from adjacency, not from a shot.