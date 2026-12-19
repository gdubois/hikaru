## Pass 226 (2026-12-19): Name-undo reverted to baseline; class A remains OPEN, lever 2 not started
Slice: coordinator wrap-up. No emulator work this pass - the user directive is to finish
without looping, and the class-A levers left are execution-trace RE, so this pass lands the
tree cleanup and the disposition only. Result: script.tsv back to the committed baseline;
class A stays open (not routed to a known limit - the house-rule condition is not met).
### The revert (text/script.tsv)
The only uncommitted change was the single line `0x68418 名前 N -> Name`, the "decision-50
undo" orphaned by the pass-222 cap experiment. Pass-223 ruled it routes around the
scene-append failure (the name composes) but still clips at the staged per-row 7-cell bound,
so it cannot ship without the bound fix; committed alone it regresses the visible header to a
clipped name. Reverted with `git restore text/script.tsv`; the tree is clean at the committed
"N" stopgap. The "Name" translation is correct and should be re-applied together with the
cell-count-bound fix, never standalone.
### Class A disposition (crt_record + record_details, the open gate FAIL x2)
Two upstream stores, both unnamed (pass-223): (1) the scene-append site - pass-224 narrowed
it (on the routed path the name never reaches compose; the drop is upstream of compose,
identity unnamed); (2) the staged per-row cell-count bound (the 7-cell clip) - this is lever
2, NOT started. The house rule routes class A to a known limit only when BOTH levers
falsify; lever 2 is untouched, so that condition is not met and class A stays OPEN. Next
window is the Resume-block "Class A next window" bullet: disasm the fill body
0x080254E0-0x08025520 for the source-pointer computation, watch that buffer from step
~310000, and trace the measure-call 0x08028a64 inputs (packed extents 0-12/15-20/26-44).
### Tree state
Docs-only commit: this entry + its status.md Pass-log line + the Resume rewrite. No stage
hook, no caves.tsv row, no gate test (nothing landed). No build/ writes, no qa_shots, no
images; the EN build ROM was read-only input in prior passes and untouched here.