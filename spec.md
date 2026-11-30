# Residential Painting & Drywall Bid Estimator — Project Specification

## Purpose
Residential painting contractors and estimators often calculate room square footage, window/door deductions, paint gallon requirements, and labor hours by hand or in error-prone spreadsheets. This desktop application calculates accurate net paintable surface area, primer and finish paint quantities (including 5-gallon bucket optimization), estimated labor hours, and an itemized client bid across multiple rooms.

## Users
- **Primary User:** Small residential painting contractors, estimators, and project managers who bid interior repaint and new-drywall projects.
- **What They Already Know:** Basic room dimensions (length, width, ceiling height), standard door/window counts, local paint prices per gallon, and crew hourly labor rates. They do not need programming knowledge.

## Platform and Structure
- **Platform:** Python 3 Desktop Application built with `Tkinter` (standard library, zero external dependency issues across Mac and Windows).
- **Entry Point:** `python app.py`
- **Repository File Structure:**
  - `app.py` — Main Tkinter GUI, multi-room input forms, quote display, and CSV/text export.
  - `estimator.py` — Pure calculation engine (geometry, surface area deductions, gallon rounding, bucket optimization, labor & cost math) isolated from the UI for easy testing.
  - `test_validation.py` — Automated test script running all validation cases, property checks, and edge cases from `spec.md`.
  - `spec.md` — Project specification, design review, validation plan, and team workflow.
  - `AGENTS.md` — Team coding agent rules.
  - `prompts.md` — Running log of all teammate prompts and agent actions.

## Inputs
1. **Project & Rate Settings (Global):**
   - Project / Client Name (text)
   - Primer Cost per Gallon ($ USD, default: $28.00)
   - Finish Paint Cost per Gallon ($ USD, default: $45.00)
   - 5-Gallon Bucket Discount ($ USD off per 5-gal bucket vs. 5 single gallons, default: $15.00)
   - Labor Rate per Hour ($ USD/hr, default: $55.00)
   - Waste / Contingency Factor (%, default: 10%)
2. **Room-by-Room Inputs (Add/Edit/Remove multiple rooms):**
   - Room Name (e.g., "Living Room", "Master Bedroom")
   - Length (ft), Width (ft), Ceiling Height (ft)
   - Include Ceiling? (Yes/No checkbox)
   - Surface Condition: `Repaint (Good Condition)` (0 primer coats) or `New Drywall / Bare Patch` (1 PVA primer coat)
   - Finish Coats (integer: 1, 2, or 3; default: 2)
   - Standard Doors Count (integer >= 0; 21 sq ft deduction each)
   - Standard Windows Count (integer >= 0; 15 sq ft deduction each)
   - Baseboard / Trim Linear Feet (ft >= 0; optional trim painting toggle)

### Input Widgets
- Use `ttk.Entry` widgets for project name, rates, waste factor, room name, dimensions, opening counts, and trim length. Store entry contents as text and parse/validate them before calculating or changing the room list.
- Use `ttk.Checkbutton` for `Include Ceiling` and `Paint Trim`.
- Use `ttk.Combobox(state="readonly")` for Surface Condition, with exactly `Repaint (Good Condition)` and `New Drywall / Bare Patch`, and for Finish Coats, with exactly `1`, `2`, and `3`.
- Use a `ttk.Treeview` with single selection for the room list. Show Room Name, Length (ft), Width (ft), Ceiling Height (ft), and Total Paintable Area (sq ft) columns.
- Numeric entry fields accept ordinary decimal notation where fractional values are allowed. Doors, windows, and finish coats accept whole numbers only. A blank trim-length entry means 0 linear ft; blank required dimensions, counts, or rate values are invalid.
- On selecting a room in the Treeview, load its stored values into the room input widgets without changing the stored room until Add Room or Edit Room succeeds.

## Calculations
1. **Gross Wall Area (sq ft):**
   $$\text{Gross Wall Area} = 2 \times (\text{Length} + \text{Width}) \times \text{Height}$$
2. **Openings Deduction (sq ft):**
   $$\text{Deduction} = (\text{Doors} \times 21\text{ sq ft}) + (\text{Windows} \times 15\text{ sq ft})$$
3. **Net Paintable Wall Area (sq ft):**
   $$\text{Net Wall Area} = \max(0, \text{Gross Wall Area} - \text{Deduction})$$
4. **Ceiling Area (sq ft):**
   $$\text{Ceiling Area} = \text{Length} \times \text{Width} \quad (\text{if Include Ceiling is checked, else } 0)$$
5. **Total Paintable Area (sq ft):**
   $$\text{Total Area} = \text{Net Wall Area} + \text{Ceiling Area}$$
6. **Primer Gallons Required:**
   - Coverage rate: $350\text{ sq ft/gal}$ (applied only if Surface Condition is `New Drywall / Bare Patch`).
   - $\text{Raw Primer Gallons} = \frac{\text{Total Area}}{350} \times (1 + \frac{\text{Waste \%}}{100})$, rounded up to the nearest whole gallon (`math.ceil`).
7. **Finish Paint Gallons Required:**
   - Coverage rate: $375\text{ sq ft/gal}$ per coat.
   - $\text{Raw Finish Gallons} = \frac{\text{Total Area} \times \text{Finish Coats}}{375} \times (1 + \frac{\text{Waste \%}}{100})$, rounded up to the nearest whole gallon (`math.ceil`).
8. **5-Gallon Bucket Optimization & Material Cost ($ USD):**
   - For any paint total $\ge 5$ gallons, group into 5-gallon buckets (`gallons // 5`) plus single gallons (`gallons % 5`).
   - $\text{Finish Material Cost} = (\text{Buckets} \times (5 \times \text{Gal Price} - \text{Bucket Discount})) + (\text{Singles} \times \text{Gal Price})$.
   - $\text{Primer Material Cost} = \text{Primer Gallons} \times \text{Primer Price}$.
9. **Labor Hours & Labor Cost ($ USD):**
   - Production rates: $150\text{ sq ft/hr}$ per coat for walls/ceilings (includes cutting in and rolling), plus $0.5\text{ hr}$ prep per room ($1.0\text{ hr}$ if New Drywall) and $40\text{ linear ft/hr}$ if trim is included.
   - $\text{Labor Cost} = \text{Total Labor Hours} \times \text{Labor Rate}$.

### Per-Room Labor Formula
For each room:

$$
\text{Coating Hours}
= \frac{\text{Total Area}}{150\text{ sq ft/hr}}
\times
\left(
\text{Finish Coats}
+
\begin{cases}
1 & \text{if New Drywall / Bare Patch}\\
0 & \text{if Repaint (Good Condition)}
\end{cases}
\right)
$$

$$
\text{Prep Hours}
=
\begin{cases}
1.0 & \text{if New Drywall / Bare Patch}\\
0.5 & \text{if Repaint (Good Condition)}
\end{cases}
$$

$$
\text{Trim Hours}
=
\begin{cases}
\frac{\text{Trim Linear Feet}}{40\text{ linear ft/hr}}
& \text{if trim painting is included}\\
0 & \text{otherwise}
\end{cases}
$$

$$
\text{Room Labor Hours}
= \text{Coating Hours} + \text{Prep Hours} + \text{Trim Hours}
$$

$$
\text{Total Labor Hours} = \sum \text{Room Labor Hours}
$$

$$
\text{Labor Cost} = \text{Total Labor Hours} \times \text{Labor Rate per Hour}
$$

## Project Totals and Rounding
- Calculate gross area, deductions, net area, ceiling area, room paint gallons, and room labor independently for each room.
- Apply the waste factor separately before rounding paint gallons for each room.
- Sum whole primer gallons across drywall rooms and sum whole finish gallons across all rooms.
- Sum labor hours across rooms without rounding room labor first.
- Display project totals rounded only at the final display; do not round intermediate calculations.
- Use the aggregate finish gallon total for 5-gallon bucket optimization.
- Primer gallons do not receive 5-gallon bucket pricing.

## Scope
### Included
- Add, edit, and remove rooms in one desktop project.
- Enter project-wide material and labor rates.
- Calculate room and project area, paint, labor, material, and bid totals.
- Export the itemized estimate as a text file and as CSV.
- Validate required and invalid numeric inputs before calculating.

### Not Included
- Persisting projects to a database or automatically loading a previous project.
- Geographic tax rules, sales tax, profit markup, discounts beyond the configured 5-gallon bucket discount, or subcontractor fees.
- Interior/exterior distinctions, wall texture complexity, moving furniture, custom heights per wall, spraying, specialty coatings, wall repair beyond the declared prep condition, or bid e-signatures.

## Screens
The application uses one standard Tkinter window and only the Python standard library. Build the interface with `ttk` widgets inside a padded root `ttk.Frame`; use a resizable two-column layout.

### Visual Styling
- Place a non-focusable brand strip above the existing padded content frame. Show `PAINT BID ESTIMATOR`, the subtitle `Residential Interior & Drywall Takeoff`, and a horizontal five-chip paint-swatch accent drawn with `tk.Canvas`. The content frame retains its existing row/column layout and 12 px padding.
- Use a cool-gray window background (`#F1F5F9`), white card panels (`#FFFFFF`) with slate borders (`#CBD5E1`), deep slate-blue section headings (`#1E3A5F`), and charcoal body text (`#0F172A`).
- Style Add Room and Calculate as blue primary actions (`#2563EB`) with white text. Use soft slate-gray (`#E2E8F0`) for secondary actions.
- Alternate light backgrounds in the Rooms Treeview. Highlight the Bid Total label/value in a pale-blue card with bold navy text.

### Main Window Layout
- Set the window title to `Paint Bid Estimator`, its initial size to 1200 x 850 px, and its minimum size to 980 x 700 px.
- Put the widgets in a root `ttk.Frame` with 12 px padding. Configure the root frame to fill the window; give rows 1 and 2 vertical expansion weight and both columns expansion weight 1.
- Place a `Project & Rates` `ttk.LabelFrame` in grid row 0, spanning both columns. Arrange its six fields in three equal-width columns and two rows, in row-major order: Project / Client Name, Primer Cost per Gallon (USD/gal), Finish Paint Cost per Gallon (USD/gal), 5-Gallon Bucket Discount (USD/bucket), Labor Rate per Hour (USD/hr), Waste / Contingency Factor (%). For each field, put its label directly above its `ttk.Entry`; each field occupies one grid column.
- Place a `Room Details` `ttk.LabelFrame` in row 1, column 0. Use a two-column grid with one label in column 0 and its widget in column 1 per row, in this order: Room Name (`ttk.Entry`); Length (ft) (`ttk.Entry`); Width (ft) (`ttk.Entry`); Ceiling Height (ft) (`ttk.Entry`); Include Ceiling (`ttk.Checkbutton`); Surface Condition (`ttk.Combobox`, read-only); Finish Coats (`ttk.Combobox`, read-only); Standard Doors Count (`ttk.Entry`); Standard Windows Count (`ttk.Entry`); Baseboard / Trim Linear Feet (ft) (`ttk.Entry`); Paint Trim (`ttk.Checkbutton`). Put each checkbox in column 1. Put `Add Room` and `Edit Room` `ttk.Button`s side by side beneath the fields, in that order.
- Place a `Rooms` `ttk.LabelFrame` in row 1, column 1. Put the single-select `ttk.Treeview` described in Input Widgets at the top, with a vertical `ttk.Scrollbar` attached to its right edge. Put the `Remove Room` `ttk.Button` directly below the Treeview, left aligned.
- Place a `Quote Summary` `ttk.LabelFrame` in row 2, spanning both columns. Arrange read-only label/value pairs in four equal-width columns, filling left-to-right and then top-to-bottom in this order: Gross Wall Area (sq ft), Opening Deductions (sq ft), Net Paintable Wall Area (sq ft), Ceiling Area (sq ft), Total Paintable Area (sq ft), Primer (gal), Finish Paint (gal), Finish 5-Gallon Buckets (count), Finish Single Gallons (count), Primer Material Cost (USD), Finish Material Cost (USD), Total Material Cost (USD), Total Labor Hours (hr), Labor Cost (USD), Bid Total (USD). Each pair has its label above its value. Show numeric values with the units and precision specified in Display and Export Formatting.
- Place the action/status row in row 3, spanning both columns. In order, include `Calculate`, `Export CSV`, and `Export Text` `ttk.Button`s, followed by a left-aligned `ttk.Label` used for validation errors and non-blocking warnings. Keep this message visible until corrected input or a later action replaces it.
- Expand the two main columns and the room-list/quote-summary rows when the window is resized. Do not allow the status message to cover or replace an input widget.

### Keyboard and Focus Flow
- On launch, focus the Room Name entry. The cyclic Tab sequence is: the six Project & Rates entries in their visual row-major order; the Room Details widgets in the order listed above; the Rooms Treeview; Add Room; Edit Room; Remove Room; Calculate; Export CSV; and Export Text. From the initial Room Name focus, Tab advances to Length; after Export Text, Tab wraps to Project / Client Name. Shift+Tab traverses this sequence in reverse.
- Space toggles a focused checkbutton. Arrow keys change a focused read-only combobox selection or move the Treeview selection. Return activates a focused button. Selecting a Treeview row loads it into the Room Details widgets; it does not save edits.
- Return in a Room Details entry invokes Add Room when no existing room is selected, or Edit Room when a room is selected. The action follows the same validation rules as its button.
- When validation fails, do not change the stored room or quote. Show the applicable message in the status label, focus the first invalid widget in the focus order, and select all text in that widget if it is an entry. Correcting a value and retrying clears or replaces the prior message.
- After successful Add Room, clear the room fields to their defaults and focus Room Name. After successful Edit Room, retain the edited room as the selection and focus the Room Name entry. After successful Remove Room confirmation, select the next available room (or clear the room fields if none remain) and recalculate.
- The Remove Room confirmation dialog names the selected room and offers confirmation or cancellation; cancellation leaves all application state unchanged.

### Screen Behavior
- `Add Room` adds a room only after its values pass validation; room names must be unique within the project, ignoring leading/trailing whitespace and letter case.
- `Edit Room` updates only the selected room and only after validation succeeds. `Remove Room` removes only the selected room and recalculates totals after confirmation.
- Edit and Remove are disabled when no room is selected. Selecting a different room loads its stored values and discards unfinished form edits without saving them or prompting.
- `Calculate` validates project settings and all committed room values before refreshing the quote; it does not save or include unfinished Room Details form values.
- Export buttons are disabled when the committed room list is empty. Otherwise, each export validates project settings and committed room values before opening its save dialog; unfinished Room Details form values are not saved or included. Canceling the save dialog creates no file and leaves application state unchanged.
- Use explicit units in all labels and visible numeric values. With no rooms, show 0.00 sq ft, 0 gal primer, 0 gal finish, 0.00 hr labor, and $0.00 material/labor/bid totals.

### Project and Rate Fields
- `Project / Client Name`: optional text; blank exports as `Unnamed Project`.
- `Primer Cost per Gallon (USD/gal)`: default $28.00.
- `Finish Paint Cost per Gallon (USD/gal)`: default $45.00.
- `5-Gallon Bucket Discount (USD/bucket)`: default $15.00.
- `Labor Rate per Hour (USD/hr)`: default $55.00.
- `Waste / Contingency Factor (%)`: default 10%.

### Room Fields
- `Room Name`: required text.
- `Length (ft)`, `Width (ft)`, `Ceiling Height (ft)`: required numbers greater than 0.
- `Include Ceiling`: unchecked by default.
- `Surface Condition`: Repaint (Good Condition) by default.
- `Finish Coats`: 1, 2, or 3; default 2.
- `Standard Doors Count`: whole number 0 or greater.
- `Standard Windows Count`: whole number 0 or greater.
- `Baseboard / Trim Linear Feet (ft)`: optional; 0 or greater. Blank is equivalent to 0.
- `Paint Trim`: checkbox; unchecked by default.

### Quote Panel
Show gross wall area, opening deductions, net paintable wall area, ceiling area, total paintable area, primer gallons, finish gallons, finish bucket count and remainder single-gallon count, primer material cost, finish material cost, total material cost, total labor hours, labor cost, and bid total.

## Input Validation and Error Handling
- Reject negative lengths, widths, heights, counts, trim feet, costs, labor rates, bucket discounts, or waste factors.
- Allow waste factors only from 0% through 100%.
- Reject non-integer finish coat and opening count values.
- Reject a bucket discount greater than 5 times the finish paint price.
- Reject blank or duplicate room names.
- For numeric parse failures, show the field name and accepted unit/range in a visible validation message.
- Use these exact user-facing messages for the specified room validation failures:
  - Negative Length: `Length (ft) must be greater than 0. Enter a positive number of feet.`
  - Negative Width: `Width (ft) must be greater than 0. Enter a positive number of feet.`
  - Negative Ceiling Height: `Ceiling Height (ft) must be greater than 0. Enter a positive number of feet.`
  - Negative Standard Doors Count: `Standard Doors Count must be 0 or greater. Enter a whole number.`
  - Negative Standard Windows Count: `Standard Windows Count must be 0 or greater. Enter a whole number.`
  - Negative Baseboard / Trim Linear Feet: `Baseboard / Trim Linear Feet (ft) must be 0 or greater. Enter a non-negative number of feet.`
  - Blank or whitespace-only Room Name: `Room Name is required. Enter a room name.`
- If opening deductions exceed Gross Wall Area, show this non-blocking warning: `Opening deductions ({deduction} sq ft) exceed Gross Wall Area ({gross} sq ft). Net Paintable Wall Area is set to 0.00 sq ft.` Format both interpolated values to 2 decimal places. Preserve the existing clamp-to-zero calculation; this warning does not invalidate the room or prevent calculation/export.
- Do not perform or display calculations until all required project and active room values are valid.
- Clamp net paintable wall area to 0 sq ft when opening deductions exceed gross wall area.
- Never silently substitute 0 for an invalid positive-length or required rate field.
- `Calculate` should leave existing values unchanged if validation fails and focus the first invalid field.
- Export actions are disabled or produce a validation message unless at least one valid room exists.
- Use only the Python standard library.

## Display and Export Formatting
- Length, width, height, trim feet, opening deductions, and areas: 2 decimal places with units.
- Waste factor: 1 decimal place plus `%`.
- Gallon quantities: whole gallons.
- Labor hours: 2 decimal places.
- Currency: 2 decimal places with a `$` prefix.
- Negative project values must never be displayed.
- Both client quote formats include all committed rooms in their current list order and the latest valid project settings. They exclude uncommitted Room Details form values. A blank project name is exported as `Unnamed Project`.
- Export the selected path exactly as chosen; do not append or replace its extension. CSV uses UTF-8, comma delimiters, and standard CSV quoting, with no title or explanatory rows before its header. Text uses UTF-8 and the exact section and line order below.

### CSV Client Quote
The first record is this exact header row, with the columns in this order:

```csv
Record Type,Project Name,Room Name,Length (ft),Width (ft),Ceiling Height (ft),Include Ceiling,Surface Condition,Finish Coats (count),Standard Doors (count),Standard Windows (count),Trim Linear Feet (ft),Paint Trim,Primer Cost per Gallon (USD/gal),Finish Paint Cost per Gallon (USD/gal),Finish 5-Gallon Bucket Discount (USD/bucket),Labor Rate (USD/hr),Waste Factor (%),Gross Wall Area (sq ft),Opening Deductions (sq ft),Net Wall Area (sq ft),Ceiling Area (sq ft),Total Paintable Area (sq ft),Primer Gallons (gal),Finish Gallons (gal),Room Labor Hours (hr),Room Labor Cost (USD),Project Gross Wall Area (sq ft),Project Opening Deductions (sq ft),Project Net Wall Area (sq ft),Project Ceiling Area (sq ft),Project Total Paintable Area (sq ft),Project Primer Gallons (gal),Project Finish Gallons (gal),Finish 5-Gallon Buckets (count),Finish Single Gallons (count),Primer Material Cost (USD),Finish Material Cost (USD),Total Material Cost (USD),Total Labor Hours (hr),Labor Cost (USD),Bid Total (USD)
```

- After the header, write one `Room` record per committed room, in room-list order, followed by exactly one `Project Total` record. Every record has exactly the header's 42 fields.
- `Room` records populate the project name and settings, that room's inputs and calculations, and its room labor cost. Leave all `Project ...` area/gallon columns and the project bucket, single-gallon, material-cost, total-labor, labor-cost, and bid-total columns empty.
- The `Project Total` record populates the project name and settings and all project-level area, gallon, bucket, material-cost, labor, and bid-total columns. Leave room name, room input, and room calculation columns empty.
- Use `Yes` or `No` for both boolean columns and the exact Surface Condition choices from Inputs. Counts and gallons are base-10 whole numbers; dimensions, trim feet, areas, waste, and labor hours use the precision specified above. Currency fields are decimal numbers with two places and no `$` sign; units are provided by the header. Leave only the inapplicable columns described above empty.

### Text Client Quote
Write one human-readable quote with these sections and lines in this order; omit angle-bracketed descriptions and substitute the calculated value. Keep the labels, capitalization, and ordering shown:

```text
PAINT BID ESTIMATOR - CLIENT QUOTE
Project: <project name or Unnamed Project>

PROJECT / RATE SETTINGS
Primer cost: $<0.00> USD/gal
Finish paint cost: $<0.00> USD/gal
Finish 5-gallon bucket discount: $<0.00> USD/bucket
Labor rate: $<0.00> USD/hr
Waste / contingency: <0.0>%

ROOM DETAILS
Room: <room name>
Dimensions: <0.00> ft length x <0.00> ft width x <0.00> ft ceiling height
Include ceiling: <Yes or No>
Surface condition: <exact condition choice>
Finish coats: <integer> coats
Standard doors: <integer> doors
Standard windows: <integer> windows
Trim painting: <Yes or No>
Trim length: <0.00> linear ft
Gross wall area: <0.00> sq ft
Opening deductions: <0.00> sq ft
Net paintable wall area: <0.00> sq ft
Ceiling area: <0.00> sq ft
Total paintable area: <0.00> sq ft
Primer required: <integer> gal
Finish paint required: <integer> gal
Room labor: <0.00> hr
Room labor cost: $<0.00> USD

PROJECT TOTALS
Gross wall area: <0.00> sq ft
Opening deductions: <0.00> sq ft
Net paintable wall area: <0.00> sq ft
Ceiling area: <0.00> sq ft
Total paintable area: <0.00> sq ft
Primer required: <integer> gal
Finish paint required: <integer> gal
Finish 5-gallon buckets: <integer> buckets
Finish single gallons: <integer> gal
Primer material cost: $<0.00> USD
Finish material cost: $<0.00> USD
Total material cost: $<0.00> USD
Total labor: <0.00> hr
Labor cost: $<0.00> USD
BID TOTAL: $<0.00> USD
```

- Repeat the `Room:` through `Room labor cost:` block once per committed room in room-list order. Separate room blocks and the settings/totals sections with one blank line. Do not insert room numbers or extra fields.
- Use the stated units and precision literally, including for zero values. Use `Yes`/`No` for booleans and the exact Surface Condition choice. The project totals are aggregate calculations; do not sum or imply per-room paint material costs because finish bucket optimization is project-wide.
- User-selected export paths may be `.csv` or `.txt`; do not add an extension automatically.

## Architecture and Modules
### estimator.py
- Keep geometry and financial calculations pure and independent of Tkinter.
- Define dataclasses or dictionaries for project settings and room inputs.
- Return structured room results and project totals for testable calculation.
- Raise `ValueError` with a field-specific message for invalid inputs.
- No file I/O, Tkinter imports, or display formatting.

### app.py
- Own Tkinter widgets, validation presentation, room list state, and export dialogs.
- Call estimator functions and consume structured results.
- Keep export formatting and display formatting in the UI layer.
- Recalculate after add/edit/remove or when `Calculate` is pressed.

### test_validation.py
- Run as `python test_validation.py`.
- Execute every validation case, property check, and edge case in this specification.
- Use no third-party test packages.
- Exit nonzero if any case fails.

## Design Review
- `Tkinter` keeps setup simple and uses only the Python standard library.
- Geometry and pricing are separate from the UI so every formula can be unit tested.
- Room gallons are waste-adjusted and rounded up individually before project aggregation.
- Finish gallons are bucket-optimized at project level; primer gallons are never bucket-priced.
- New drywall adds one primer application coat and 1.0 hr prep; repaint adds no primer and 0.5 hr prep.
- Net wall area is clamped at 0 sq ft; ceiling area remains independent.
- The 5-gallon bucket discount applies only to finish paint.
- Tax, profit markup, and sales tax settings are intentionally outside scope.
- **Startup focus versus tab order — Accepted:** Keep Room Name as the initial focus. The tab sequence is cyclic and follows the listed order: from initial Room Name, Tab advances to Length; after Export Text, it wraps to Project / Client Name and continues through the six project fields before Room Name. **Rejected:** Moving startup focus to Project / Client Name.
- **Selecting a room with an unfinished form edit — Accepted:** Selecting a different room immediately loads that room's stored values and discards unfinished form edits without a confirmation prompt. Selection alone never saves edits. **Rejected:** Adding a discard-confirmation dialog.
- **Edit and Remove without a selection — Accepted:** Keep Edit Room and Remove Room disabled until a room is selected; Add Room remains available. **Rejected:** Leaving these buttons enabled and showing an error after activation.
- **Calculation and export with unfinished room entries — Accepted:** Calculate and export use committed room records and current project settings only; values still in the Room Details form are not silently saved or included. Validate project settings and committed rooms before calculating or opening an export dialog. Canceling an export save dialog creates no file and changes no application state. **Rejected:** Implicitly saving the form or exporting a partially entered room.
- **Removing a room — Accepted:** Remove Room opens a confirmation dialog naming the selected room, with Cancel as the default action. Cancel leaves the room list, selection, form, and quote unchanged; confirming removes the room and follows the existing next-room selection/recalculation behavior. **Rejected:** Deleting immediately on the first click.

## Validation Plan
Run `python test_validation.py` after implementation and after every later code change.

All expected values use feet (ft), square feet (sq ft), gallons (gal), linear feet (linear ft), labor hours (hr), and US dollars (USD).

### Required Validation Cases
1. **Standard repaint room**
   - 10 ft length, 12 ft width, 8 ft height, no ceiling, 1 door, 2 windows, repaint, 2 finish coats, 10% waste, no trim.
   - Gross wall: 352.00 sq ft; deduction: 51.00 sq ft; net wall: 301.00 sq ft; ceiling: 0.00 sq ft; total: 301.00 sq ft.
   - Primer: 0 gal; finish: 2 gal; labor: 4.51 hr.

2. **Ceiling included**
   - 12 ft length, 12 ft width, 8 ft height, include ceiling, no openings, repaint, 2 finish coats, 10% waste.
   - Gross wall: 384.00 sq ft; net wall: 384.00 sq ft; ceiling: 144.00 sq ft; total: 528.00 sq ft.
   - Finish: 4 gal; primer: 0 gal.

3. **New drywall bucket optimization**
   - 20 ft length, 20 ft width, 8 ft height, include ceiling, no openings, new drywall, 2 finish coats, 10% waste.
   - Total paintable: 1,040.00 sq ft; primer: 4 gal; finish: 7 gal.
   - Grouping: 1 bucket of 5 gal and 2 single gallons.
   - Finish material cost at $45.00/gal and $15.00/bucket: $300.00 USD.
   - Labor: 21.80 hr.

4. **Multi-coat, high-ceiling room with custom rates**
   - Inputs: one 18.00 ft long by 14.00 ft wide room with a 12.00 ft ceiling; include the ceiling; 1 door; 2 windows; New Drywall / Bare Patch; 3 finish coats; 15.0% waste; include 60.00 linear ft of trim painting.
   - Custom rates: primer $32.50 USD/gal; finish paint $52.00 USD/gal; bucket discount $20.00 USD/bucket; labor $68.00 USD/hr.
   - Gross wall area: `2 × (18.00 ft + 14.00 ft) × 12.00 ft = 768.00 sq ft`.
   - Opening deduction: `(1 door × 21 sq ft) + (2 windows × 15 sq ft) = 51.00 sq ft`.
   - Net wall area: `max(0 sq ft, 768.00 sq ft - 51.00 sq ft) = 717.00 sq ft`.
   - Ceiling area: `18.00 ft × 14.00 ft = 252.00 sq ft`.
   - Total paintable area: `717.00 sq ft + 252.00 sq ft = 969.00 sq ft`.
   - Raw primer: `(969.00 sq ft ÷ 350 sq ft/gal) × (1 + 15.0% ÷ 100) = 3.18 gal`; round up to 4 gal.
   - Raw finish: `(969.00 sq ft × 3 coats ÷ 375 sq ft/gal) × (1 + 15.0% ÷ 100) = 8.91 gal`; round up to 9 gal.
   - Finish grouping: `9 gal ÷ 5 gal/bucket = 1 bucket` with `4 single gal` remaining.
   - Primer cost: `4 gal × $32.50 USD/gal = $130.00 USD`.
   - Finish cost: `1 bucket × (5 gal × $52.00 USD/gal - $20.00 USD/bucket) + 4 gal × $52.00 USD/gal = $448.00 USD`.
   - Total material cost: `$130.00 USD + $448.00 USD = $578.00 USD`.
   - Coating labor: `(969.00 sq ft ÷ 150 sq ft/hr) × (3 finish coats + 1 primer coat) = 25.84 hr`.
   - Prep labor: `1.00 hr` for New Drywall / Bare Patch.
   - Trim labor: `60.00 linear ft ÷ 40 linear ft/hr = 1.50 hr`.
   - Total labor: `25.84 hr + 1.00 hr + 1.50 hr = 28.34 hr`.
   - Labor cost: `28.34 hr × $68.00 USD/hr = $1,927.12 USD`.
   - Bid total: `$578.00 USD + $1,927.12 USD = $2,505.12 USD`.

5. **Exact bucket boundary**
   - Finish gallon total exactly 5 gal.
   - Grouping: 1 bucket of 5 gal and 0 singles.
   - Finish material cost at $45.00/gal and $15.00/bucket: $210.00 USD.

6. **Opening deduction clamp**
   - 10 ft length, 10 ft width, 8 ft height, no ceiling, 100 doors, repaint, 2 finish coats.
   - Gross wall: 320.00 sq ft; net wall: 0.00 sq ft; total: 0.00 sq ft.
   - Primer: 0 gal; finish: 0 gal; labor: 0.50 hr.

7. **Trim labor**
   - 10 ft length, 10 ft width, 8 ft height, no ceiling, no openings, repaint, 1 finish coat, 100.00 linear ft trim, trim painting included, 0% waste.
   - Area: 320.00 sq ft; painting: 2.13 hr; prep: 0.50 hr; trim: 2.50 hr; total: 5.13 hr.

8. **Project aggregate finish gallons**
   - Two 10 ft by 10 ft rooms at 8 ft height, no ceilings or openings, repaint, 1 finish coat, 10% waste.
   - Each room finish: 1 gal; project finish: 2 gal; no 5-gallon bucket is purchased.

### Edge Cases
- **Zero openings:** A 10.00 ft by 12.00 ft room with an 8.00 ft ceiling, no ceiling included, 0 doors, 0 windows, repaint, 2 finish coats, and 0% waste has 352.00 sq ft gross wall area, 0.00 sq ft deductions, 352.00 sq ft net wall area, 2 gal finish, and 5.19 hr labor. Zero opening counts are valid and do not produce a warning.
- **Deductions larger than wall area:** A 10.00 ft by 10.00 ft room with an 8.00 ft ceiling, no ceiling included, 16 doors, 0 windows, repaint, and 2 finish coats has 320.00 sq ft gross wall area and 336.00 sq ft deductions. Show `Opening deductions (336.00 sq ft) exceed Gross Wall Area (320.00 sq ft). Net Paintable Wall Area is set to 0.00 sq ft.` Clamp net wall area and total paintable area to 0.00 sq ft; primer and finish are 0 gal, and repaint prep labor remains 0.50 hr. This warning is non-blocking.
- **Zero-area input:** A room with Length 0.00 ft, Width 10.00 ft, and Ceiling Height 8.00 ft is invalid because each dimension must be greater than 0 ft. Reject the room without calculating or changing the committed room list or quote; show `Length (ft) must be greater than 0. Enter a positive number of feet.`, focus Length, and select its entry text. Apply the corresponding field-specific message and focus behavior if Width or Ceiling Height is 0 ft.

### Property Checks
- Gross wall area equals `2 * (length + width) * height`.
- Opening deduction equals `door count * 21 sq ft + window count * 15 sq ft`.
- Net wall area is 0 or greater and never exceeds gross wall area.
- Ceiling area is 0 unless included.
- Primer gallons are 0 for repaint rooms.
- Nonzero paint totals are positive integers equal to `ceil(raw gallons)`.
- Bucket count plus single gallons equals the project finish gallon total.
- Bucket material cost follows the formula in this specification.
- Labor cost equals total labor hours multiplied by the configured labor rate within displayed precision.
- Project bid total equals material cost plus labor cost.
- Removing or editing a room never changes another room's stored inputs.
- CSV and text exports include every currently valid room and final project totals.

### Validation Results
The validation suite was run after pulling commit `c535d80`. The requested command `python test_validation.py` could not start because this environment has no `python` executable. Running the same suite as `python3 test_validation.py` passed all 18 tests. The actual values below are from `calculate_project`, the calculation output consumed by the application; labor hours are shown at calculation precision with the application display rounded to 2 decimal places.

1. **Standard repaint room — Match: Yes.** Actual: gross wall 352.00 sq ft; opening deductions 51.00 sq ft; net wall 301.00 sq ft; ceiling 0.00 sq ft; total paintable area 301.00 sq ft; primer 0 gal; finish 2 gal (0 buckets, 2 single gal); material cost $90.00 USD; labor 4.5133 hr (4.51 hr displayed), labor cost $248.23 USD; bid total $338.23 USD.
2. **Ceiling included — Match: Yes.** Actual: gross and net wall 384.00 sq ft; opening deductions 0.00 sq ft; ceiling 144.00 sq ft; total paintable area 528.00 sq ft; primer 0 gal; finish 4 gal (0 buckets, 4 single gal); material cost $180.00 USD; labor 7.5400 hr (7.54 hr displayed), labor cost $414.70 USD; bid total $594.70 USD.
3. **New drywall bucket optimization — Match: Yes.** Actual: gross wall 640.00 sq ft; opening deductions 0.00 sq ft; net wall 640.00 sq ft; ceiling 400.00 sq ft; total paintable area 1,040.00 sq ft; primer 4 gal; finish 7 gal (1 bucket, 2 single gal); primer cost $112.00 USD; finish cost $300.00 USD; total material cost $412.00 USD; labor 21.8000 hr (21.80 hr displayed), labor cost $1,199.00 USD; bid total $1,611.00 USD.
4. **Custom rates, high ceiling, and multiple coats — Match: Yes.** Actual: gross wall 768.00 sq ft; opening deductions 51.00 sq ft; net wall 717.00 sq ft; ceiling 252.00 sq ft; total paintable area 969.00 sq ft; primer 4 gal; finish 9 gal (1 bucket, 4 single gal); primer cost $130.00 USD; finish cost $448.00 USD; total material cost $578.00 USD; labor 28.3400 hr (28.34 hr displayed), labor cost $1,927.12 USD; bid total $2,505.12 USD.
5. **Exact bucket boundary — Match: Yes.** Actual: gross and net wall 1,475.00 sq ft; opening deductions 0.00 sq ft; ceiling 100.00 sq ft; total paintable area 1,575.00 sq ft; primer 0 gal; finish 5 gal (1 bucket, 0 single gal); finish and total material cost $210.00 USD; labor 11.0000 hr (11.00 hr displayed), labor cost $605.00 USD; bid total $815.00 USD.
6. **Opening deduction clamp — Match: Yes.** Actual: gross wall 320.00 sq ft; opening deductions 2,100.00 sq ft; net wall and total paintable area 0.00 sq ft; primer 0 gal; finish 0 gal (0 buckets, 0 single gal); labor 0.5000 hr (0.50 hr displayed); material cost $0.00 USD; labor cost and bid total $27.50 USD. The result flags that deductions exceed gross wall area.
7. **Trim labor — Match: Yes.** Actual: gross, net, and total paintable area 320.00 sq ft; opening deductions and ceiling 0.00 sq ft; primer 0 gal; finish 1 gal (0 buckets, 1 single gal); material cost $45.00 USD; labor 5.1333 hr (5.13 hr displayed), labor cost $282.33 USD; bid total $327.33 USD.
8. **Project aggregate finish gallons — Match: Yes.** Actual: each room has 320.00 sq ft paintable area, 1 finish gal, and 2.6333 hr labor; project gross, net, and total paintable area 640.00 sq ft; primer 0 gal; finish 2 gal (0 buckets, 2 single gal); material cost $90.00 USD; labor 5.2667 hr (5.27 hr displayed), labor cost $289.67 USD; bid total $379.67 USD.

**Property checks — all pass.** Geometry, opening deductions, clamping, ceiling inclusion, primer applicability, and positive integer gallon rounding passed across 4 input combinations. Bucket decomposition was verified for each finish total from 0 through 15 gal; project bucket grouping and primer/finish material costs passed for 5 room-size inputs. Project area aggregates, unrounded labor-hour summation, labor cost at $63.25 USD/hr, and bid-total arithmetic passed. Recalculation/edit isolation preserved the original calculator inputs and room order; the test does not exercise the UI's remove-room action. Export checks passed for the exact 42-column CSV schema and records, text quote template, and exporting committed rooms rather than unfinished form values.

**Edge cases — all tested calculation outcomes match.**
- **Zero openings:** Actual: gross wall 352.00 sq ft; deductions 0.00 sq ft; net wall 352.00 sq ft; finish 2 gal; labor 5.1933 hr (5.19 hr displayed); no excessive-deduction warning.
- **Deductions larger than wall area:** Actual: gross wall 320.00 sq ft; deductions 336.00 sq ft; net wall and total paintable area 0.00 sq ft; primer 0 gal; finish 0 gal; labor 0.5000 hr (0.50 hr displayed); excessive-deduction flag is true.
- **Zero dimensions:** Length, Width, and Ceiling Height of 0 ft each raise the expected field-specific `ValueError`. This test exercises calculation validation and error text; GUI focus, selection, and preservation of the displayed quote are not exercised by this headless validation suite.

### Build Acceptance
- `python app.py` launches on Python 3.
- `python test_validation.py` passes with no failures.
- All required validation cases and property checks are represented in `test_validation.py`.
- Users can add, edit, remove, calculate, and export rooms.
- A room or project can be exported without third-party dependencies.
- All displayed/exported quantities retain US Customary units.
- No external package install is required.

## Team Workflow
- Before starting a task, read `spec.md` and run `git pull`.
- Do not write application code until this specification is complete and reviewed.
- Part 2 deliverables and definition of done:
  - **Graham Johnson — estimator and calculations (`estimator.py`):** Implement pure, Tkinter-independent geometry, paint quantities, bucket optimization, labor, and cost calculations using the formulas and rounding rules in this specification. Return structured room results and project totals; reject invalid inputs with field-specific `ValueError` messages. Done when each calculation produces the stated values for the Required Validation Cases, invalid input is rejected without silent substitutions, and the module performs no UI or file I/O.
  - **Abby — application UI and exports (`app.py`):** Implement the specified Tkinter layout, room/project input workflows, validation presentation, quote display, and CSV/text save flows. Done when the specified focus, selection, add/edit/remove, warning, disabled-button, and cancel-dialog behaviors work; the displayed quote uses the specified units and precision; and exported files match the exact CSV header/record rules and text section/template above, including the final project totals.
  - **Trevor Crump — integration, validation tests, and final acceptance (`test_validation.py` and end-to-end review):** Integrate the estimator and UI, maintain automated coverage for every Required Validation Case, Edge Case, and Property Check, and verify the completed application against Build Acceptance. Done when `python test_validation.py` passes, `python app.py` launches, a manual add/edit/remove/calculate/export walkthrough succeeds, both exported formats match this specification (including row/section order and project totals), and no third-party dependency is required.
- Implement estimator logic and validation first, then wire it into Tkinter.
- Add or update validation cases in `test_validation.py` for every calculation behavior change.
- Run `python test_validation.py` after every application code change before committing. For documentation-only changes, review the changed specification and prompt log; no application test is required.
- Do not fix unrelated pre-existing issues.
- Keep `spec.md`, `AGENTS.md`, and `prompts.md` in sync with confirmed behavior.
- Record every teammate prompt or agent action in `prompts.md` with the Git-configured user name, requested change, changed files, and result.
- Commit and push only passing changes; never amend a commit unless explicitly requested.
