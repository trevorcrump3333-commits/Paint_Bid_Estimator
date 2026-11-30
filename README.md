# Paint Bid Estimator

Paint Bid Estimator is a Python 3 desktop app for small residential painting
contractors, estimators, and project managers. It turns room measurements and
project rates into a multi-room interior paint and drywall estimate, including
paintable area, primer and finish gallons, finish-paint bucket optimization,
labor, material costs, and a client-ready bid. It uses Tkinter and the Python
standard library; no third-party packages are required.

## How to use it

1. Start the app using the instructions in [Running the app](#running-the-app).
2. Enter a project or client name and review the project-wide primer and finish
   prices, 5-gallon bucket discount, labor rate, and waste allowance. Defaults
   are provided and can be changed for the project.
3. In **Room Details**, enter a room name and its length, width, and ceiling
   height in feet. Choose whether to include the ceiling, select the surface
   condition and finish-coat count, and enter door/window counts. Optionally
   enter trim length in linear feet and select **Paint Trim**.
4. Select **Add Room**. Repeat for each room. Select an existing room to load
   its saved inputs; use **Edit Room** to update it or **Remove Room** to delete
   it.
5. Select **Calculate** to refresh the estimate for all committed rooms. Review
   the area, gallon, labor, material-cost, and bid-total values in **Quote
   Summary**.
6. Select **Export CSV** or **Export Text** to save the itemized client quote.
   The export includes committed rooms and project totals, not unfinished room
   form entries.

### Screenshots

The room-entry screenshot shows project rates, room inputs, and the multi-room
list:

![Paint Bid Estimator room setup and room list](screenshots/paint-bid-estimator-room-setup.png)

The quote screenshot shows the calculated project summary and export controls:

![Paint Bid Estimator quote summary and export controls](screenshots/paint-bid-estimator-quote-summary.png)

## Running the app

Requirements: Python 3 with Tkinter available. The app has no external
dependencies and uses only the Python 3 standard library.

From the repository directory, run:

```bash
python3 app.py
```

Run the calculation, edge-case, property, and export validation suite with:

```bash
python3 test_validation.py
```

## Estimating coverage rates

The estimator uses the project's documented planning assumptions:

| Material | Coverage assumption |
| --- | ---: |
| Primer on new drywall / bare patches | 350 sq ft/gal |
| Finish paint, per coat | 375 sq ft/gal |

These are estimating inputs, not guaranteed coverage for every product or
surface. The app applies the configured waste factor and rounds required
gallons up room by room. Actual coverage depends on the paint and primer
product, substrate porosity and condition, application method, and other job
conditions; check the selected product's label and current technical data for
final purchasing quantities.

References:

- The project formulas and default rates: [spec.md — Calculations](spec.md#calculations).
- [Benjamin Moore Paint Calculator](https://www.benjaminmoore.com/en-us/paint-calculator) — a manufacturer estimating reference that notes its output is a rough estimate and that actual needs vary.
- [Sherwin-Williams Paint Calculator](https://www.sherwin-williams.com/homeowners/color/color-selection-tools/paint-calculator) — a manufacturer estimating tool for comparing project quantities.

## Team contributions

This report summarizes the work documented in the project specification,
commit history, and [prompt log](prompts.md).

### Part 1 — project definition and design

- **Trevor Crump:** Established the repository guidance and completed the
  initial project specification, including the estimator's purpose, users,
  scope, core calculations, and acceptance workflow.
- **Abby Hawkins:** Expanded the specification with the concrete Tkinter screen
  layout, input widgets, keyboard/focus behavior, validation messages, and
  accepted/rejected room-selection and export workflow decisions.
- **Graham Johnson:** Extended the specification with the high-ceiling,
  multi-coat, custom-rate validation scenario; edge cases; exact CSV and text
  quote formats; and measurable Part 2 ownership and completion criteria.

### Part 2 — implementation, testing, and acceptance

- **Trevor Crump:** Ran and documented the eight validation-case results,
  property checks, and edge-case outcomes in `spec.md`; refined the interface
  spacing and visual theme; and verified that the themed UI fits the minimum
  window size.
- **Abby Hawkins:** Implemented the Tkinter application and its project/room
  workflows, validation, quote summary, and CSV/text exports. Added regression
  coverage for the exact export formats and for exporting committed rooms
  rather than unfinished form values.
- **Graham Johnson:** Implemented the Tkinter-independent calculation engine
  for geometry, paint quantities, bucket optimization, labor, and project
  costs. Added the standard-library validation suite covering all eight
  required cases, the documented edge cases, calculation properties, and
  export behavior.

## Project files

- [`app.py`](app.py) — Tkinter desktop interface and quote exports.
- [`estimator.py`](estimator.py) — Pure calculation engine.
- [`test_validation.py`](test_validation.py) — Standard-library validation
  suite.
- [`spec.md`](spec.md) — Full requirements, formulas, validation plan, and
  recorded validation results.
