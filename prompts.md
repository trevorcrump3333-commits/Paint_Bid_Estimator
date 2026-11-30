# Prompt Log

## 2026-11-30

- **Entered by:** Graham Johnson
- **Prompt:** Commit `chats/graham-chat-1.md` and `chats/graham-chat-2.md` and push them to GitHub; clarified that `chat.json` was the supplied source and approved committing a sanitized version.
- **Changed:** Sanitized `chat.json` to retain the visible user prompts and assistant replies while omitting internal/tool records and local absolute paths. No `chats/` Markdown files were present.
- **Result:** Sanitized JSON parsing, structure, path-removal, and diff checks passed.

- **Entered by:** Graham Johnson
- **Prompt:** Read `spec.md`; without writing application code, expand Outputs and Team workflow to define the exact layout/columns of exported `.txt` and `.csv` client quote files and concrete definition-of-done acceptance criteria for each team member's Part 2 deliverables. Log the work, commit, and push.
- **Changed:** Expanded `spec.md` with an exact 42-column CSV schema, room and project-total record rules, value formatting, and a text quote template with fixed sections and line order. Added Part 2 ownership and measurable acceptance criteria for Graham Johnson (estimator), Abby (UI/exports), and Trevor Crump (integration/tests/final acceptance). No application code was changed.
- **Result:** Documentation review and diff checks passed; changes committed and pushed.

- **Entered by:** Graham Johnson
- **Prompt:** Pull the latest changes from GitHub, read `AGENTS.md` and `spec.md` carefully, create `estimator.py` with pure Tkinter-independent geometry, paint quantities, 5-gallon bucket optimization, labor hours, cost calculations, and field-specific `ValueError` validation; do not create `app.py`.
- **Changed:** Pulled the latest `main`, implemented typed project/room inputs and structured room/project results in `estimator.py`, and corrected Validation Case 2's expected values in `spec.md` to match its stated wall-area formula after confirming that resolution with the user. No `app.py` was created.
- **Result:** The documented calculation cases, property-relevant aggregates, edge cases, exact specified room validation messages, settings validation, and Python syntax checks passed.

- **Entered by:** Graham Johnson
- **Prompt:** Read `spec.md` and `estimator.py`; create a standard-library-only `test_validation.py` covering all eight Required Validation Cases, all three Edge Cases, and the calculation Property Checks. Run the tests, log the work, commit, and push.
- **Changed:** Added a `unittest` suite covering the eight specified calculations, the three edge-case scenarios (including field-specific zero-dimension errors), geometry and paint-rounding properties, bucket/material-cost formulas, project labor/bid aggregation, and room-input isolation.
- **Result:** All 15 tests passed with `python3 test_validation.py`. The requested `python test_validation.py` command could not start because this environment has no `python` executable; Python 3 is available as `python3`.

- **Entered by:** Graham Johnson
- **Prompt:** Pull the latest changes from GitHub, read `spec.md`, and without writing application code, expand the Validation plan by adding a fourth hand-worked test case for a multi-coat high-ceiling room with custom rates, plus concrete edge cases for zero openings, deductions larger than wall area, and zero-area input handling. Log the work, commit, and push.
- **Changed:** Pulled the latest `main` from GitHub. Added a fully calculated high-ceiling New Drywall case with custom material/labor rates, three finish coats, waste, and trim, plus the three requested edge cases and expected UI/calculation behavior. Updated this prompt log. No application code was changed.
- **Result:** Worked as requested; documentation-only changes were reviewed, committed, and pushed.

## 2026-11-30

- **Entered by:** Abby
- **Prompt:** Pull the latest GitHub changes, read `spec.md`, and without writing application code, expand the Screens and Inputs sections with exact Tkinter widget layouts, keyboard/focus flow, and user-facing messages for invalid room inputs (negative numbers, blank room names, or deductions exceeding gross wall area).
- **Changed:** Expanded `spec.md` with `ttk` widget mappings, the main window's grid layout, keyboard/focus behavior, and exact validation messages. Excessive opening deductions retain the existing clamp-to-zero calculation and produce a non-blocking warning. No application code was changed.
- **Result:** Worked as requested; documentation updated after confirming the latest `main` was already pulled.

- **Entered by:** Abby
- **Prompt:** Read `spec.md` and critically review the full specification for remaining ambiguities in UI behavior or user workflow. Add at least three new design review items and the team's Accepted/Rejected decisions to Design review, without writing code; log the work, commit, and push.
- **Changed:** Added five accepted/rejected workflow decisions to `spec.md` and aligned the tab sequence, room selection, button availability, calculation/export scope, and removal confirmation behavior. No application code was changed.
- **Result:** Worked as requested; documentation changes were reviewed, committed, and pushed.

- **Entered by:** Trevor Crump
- **Prompt:** Read spec.md and finish the project specification so it is ready to build, without writing application code.
- **Changed:** Expanded `spec.md` with scope, UI behavior, input validation, display/export requirements, module boundaries, design review, validation cases, acceptance criteria, and team workflow.
- **Result:** Spec review complete; no application code was changed.

- **Entered by:** Abby
- **Prompt:** Pull the latest changes from GitHub, read AGENTS.md, spec.md, and estimator.py, create app.py with the specified Tkinter layout, workflows, validation, warning messages, and focus flow; run `python test_validation.py`, log the work, commit, and push.
- **Changed:** Pulled the latest `main` and created `app.py` with the two-column Tkinter/ttk interface, project and room validation, add/edit/remove/calculate flows, quote summary, keyboard focus handling, non-blocking opening-deduction warnings, and exact CSV/text quote exports. Calculate refreshes the committed quote without discarding unfinished Room Details edits.
- **Result:** The 15 validation tests passed with `python3 test_validation.py`; `python test_validation.py` could not run because this environment has no `python` executable. Python 3 compilation, CSV/text formatting checks, Tk widget-construction smoke check, and diff whitespace checks passed.

- **Entered by:** Abby
- **Prompt:** Read `spec.md` and `app.py`; implement the exact 42-column CSV and text quote exports, add automated CSV/text formatting and room-state isolation tests in `test_validation.py`, run `python test_validation.py`, log the work, commit, and push.
- **Changed:** Confirmed `app.py` already implements the specified CSV and text export behavior. Added regression tests that assert the exact CSV header, 42-field room/project records and values, the full text template, and that export results use only committed rooms rather than unfinished form values. No application code changes were needed.
- **Result:** All 18 tests passed with `python3 test_validation.py`. The requested `python test_validation.py` command could not start because this environment has no `python` executable.

- **Entered by:** Trevor Crump
- **Prompt:** Pull the latest GitHub changes, run `python test_validation.py`, inspect all outputs, add a Validation Results section to `spec.md` covering all eight validation cases, property checks, and edge cases, log the work, commit, and push.
- **Changed:** Pulled the latest `main`, ran the validation suite, recorded actual calculation outputs and match status for all eight required cases, summarized property-check and export results, and documented actual edge-case outputs and the limits of headless GUI validation in `spec.md`. Added this prompt-log entry. No application code was changed.
- **Result:** `python` was unavailable in this environment, so the exact requested command could not start; `python3 test_validation.py` passed all 18 tests. Actual outputs matched all eight case expectations, all exercised property checks and edge cases passed, and the test suite's export checks passed.

- **Entered by:** Trevor Crump
- **Prompt:** In `app.py`, tighten the vertical padding slightly so Add Room, Edit Room, and the bottom row of Quote Summary are completely visible without clipping on macOS. Run `python3 test_validation.py`, log this in `prompts.md`, commit, and push to GitHub.
- **Changed:** Reduced vertical padding in Room Details, Rooms, and Quote Summary, including the room fields/action row and summary cells. Kept the specified 12 px outer padding unchanged.
- **Result:** All 18 tests passed with `python3 test_validation.py`; `app.py` compiled, and a Tk geometry check at the 1200 x 850 launch size confirmed the room action buttons and Quote Summary bottom row fit within their panels.

- **Entered by:** Trevor Crump
- **Prompt:** Preserve the specified layout structure, widget types, focus flow, and validation/export behavior while giving `app.py` a modern blue, cool-gray, and white residential-painting aesthetic, including a branded Canvas-swatch header, striped Rooms list, and highlighted Bid Total. Keep the key controls fully visible, run `python3 test_validation.py`, log the work, commit, and push.
- **Changed:** Added a separate branded header with five Canvas-drawn color chips, styled existing ttk widgets with the requested palette, striped Treeview rows, highlighted Bid Total, and tightened vertical spacing. Documented the visual styling in `spec.md`; did not change validation, export, or focus behavior.
- **Result:** All 18 tests passed with `python3 test_validation.py`. Python compilation and a Tk smoke check passed, including palette/style assertions, room-row striping, unchanged tab order, and visibility of the room action buttons and Quote Summary bottom row at both the 980 x 700 minimum and 1200 x 850 launch sizes.

- **Entered by:** Trevor Crump
- **Prompt:** Pull the latest GitHub changes and run `python3 test_validation.py`. Verify that `spec.md` has complete Validation Results for all eight cases, actual outputs, property checks, and edge cases. Rename the screenshots, create a top-level README with usage, screenshots, Python 3 standard-library run instructions, Part 1/Part 2 team contributions, and paint coverage references; organize chat files; ignore `.DS_Store` and `__pycache__/`; log, commit, and push the changes.
- **Changed:** Pulled the latest `main`; renamed both screenshots and embedded them in a new `README.md`; moved `Trevorchat1.json` to `chats/trevor-chat-1.json` and the non-empty sanitized `chat.json` to `chats/graham-chat-1.json`; added `.DS_Store` and `__pycache__/` to `.gitignore` and untracked `.DS_Store` while preserving the local file. Verified the complete Validation Results section in `spec.md`; it already records actual results for all eight cases, property checks, and edge cases, so no specification edit was needed.
- **Result:** `python3 test_validation.py` passed all 18 tests. Manufacturer paint calculators are linked in the README as estimating references; the README identifies the 350 sq ft/gal primer and 375 sq ft/gal finish rates as project planning assumptions and notes that actual product coverage varies.

- **Entered by:** Trevor Crump
- **Prompt:** Rename `chats/TrevorChat2.json` to `chats/trevor-chat-2.json`, commit, and push to GitHub.
- **Changed:** Renamed the chat transcript to `chats/trevor-chat-2.json`; no application code changed.
- **Result:** The renamed file is present. No application tests were needed for this file-only change.
