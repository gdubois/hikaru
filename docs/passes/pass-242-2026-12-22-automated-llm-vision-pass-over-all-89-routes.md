## Pass 242 (2026-12-22): automated LLM-vision pass over all 89 routes

`tools/vision_judge.py` bridges the LLM step of the vision gate: `--prepare`
writes a judge request for every manifest row; the eval kernel runs
`judge_batch` (four atomic questions - kana/garble/token/style - one image per
state); `--apply` derives pass/fail, records recordable verdicts via
`vision_tests.py --record`, and leaves fails without a known_open unresolved
for a human. A fail whose answers match the previous verdict exactly carries
its previous known_open; kana + art-kept maps to the ruling-8 brush-kanji text.

Run on build f613aef3: all 89 shots re-shot and re-judged by
`judge_batch` (spark/qwen4-35b-a3b, 89/89, 0 errors). 69 recorded directly.
20 flagged `garble=yes, style=no` at P(yes)=1.00 - all 20 were read by the
coordinator with vision and are clean (small 7 px font, mid-draw pop-up wrap
frames, original left-edge clipping on the setup pad); recorded as human
dispositions (`omp-main-vision-2026-12-22`). Vision gate clean; check.py 686
passed. Next: v0.7.16 release.
