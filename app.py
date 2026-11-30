"""Tkinter user interface for the Paint Bid Estimator."""

import csv
import math
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from estimator import (
    NEW_DRYWALL,
    REPAINT,
    ProjectResult,
    ProjectSettings,
    RoomInput,
    calculate_project,
    calculate_room,
)


CSV_HEADER = (
    "Record Type",
    "Project Name",
    "Room Name",
    "Length (ft)",
    "Width (ft)",
    "Ceiling Height (ft)",
    "Include Ceiling",
    "Surface Condition",
    "Finish Coats (count)",
    "Standard Doors (count)",
    "Standard Windows (count)",
    "Trim Linear Feet (ft)",
    "Paint Trim",
    "Primer Cost per Gallon (USD/gal)",
    "Finish Paint Cost per Gallon (USD/gal)",
    "Finish 5-Gallon Bucket Discount (USD/bucket)",
    "Labor Rate (USD/hr)",
    "Waste Factor (%)",
    "Gross Wall Area (sq ft)",
    "Opening Deductions (sq ft)",
    "Net Wall Area (sq ft)",
    "Ceiling Area (sq ft)",
    "Total Paintable Area (sq ft)",
    "Primer Gallons (gal)",
    "Finish Gallons (gal)",
    "Room Labor Hours (hr)",
    "Room Labor Cost (USD)",
    "Project Gross Wall Area (sq ft)",
    "Project Opening Deductions (sq ft)",
    "Project Net Wall Area (sq ft)",
    "Project Ceiling Area (sq ft)",
    "Project Total Paintable Area (sq ft)",
    "Project Primer Gallons (gal)",
    "Project Finish Gallons (gal)",
    "Finish 5-Gallon Buckets (count)",
    "Finish Single Gallons (count)",
    "Primer Material Cost (USD)",
    "Finish Material Cost (USD)",
    "Total Material Cost (USD)",
    "Total Labor Hours (hr)",
    "Labor Cost (USD)",
    "Bid Total (USD)",
)

WINDOW_BG = "#F1F5F9"
PANEL_BG = "#FFFFFF"
PANEL_BORDER = "#CBD5E1"
NAVY = "#1E3A5F"
TEXT = "#0F172A"
PRIMARY = "#2563EB"
SECONDARY = "#E2E8F0"
MUTED_TEXT = "#64748B"


class FormValidationError(ValueError):
    def __init__(self, message: str, widget: tk.Widget):
        super().__init__(message)
        self.widget = widget


class PaintBidEstimatorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Paint Bid Estimator")
        self.root.geometry("1200x850")
        self.root.minsize(980, 700)
        self.root.configure(background=WINDOW_BG)
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=0)
        self.root.rowconfigure(1, weight=1)
        self._configure_styles()

        self.project_name = tk.StringVar()
        self.primer_price = tk.StringVar(value="28.00")
        self.finish_price = tk.StringVar(value="45.00")
        self.bucket_discount = tk.StringVar(value="15.00")
        self.labor_rate = tk.StringVar(value="55.00")
        self.waste_percent = tk.StringVar(value="10.0")
        self.room_name = tk.StringVar()
        self.length = tk.StringVar()
        self.width = tk.StringVar()
        self.height = tk.StringVar()
        self.include_ceiling = tk.BooleanVar(value=False)
        self.surface_condition = tk.StringVar(value=REPAINT)
        self.finish_coats = tk.StringVar(value="2")
        self.doors = tk.StringVar(value="0")
        self.windows = tk.StringVar(value="0")
        self.trim_length = tk.StringVar(value="0")
        self.paint_trim = tk.BooleanVar(value=False)
        self.status = tk.StringVar()
        self.rooms: list[RoomInput] = []
        self.room_ids: list[str] = []
        self.next_room_id = 1
        self.summary_vars: dict[str, tk.StringVar] = {}
        self.project_entries: list[ttk.Entry] = []
        self.room_entries: dict[str, ttk.Entry] = {}
        self._status_widget: tk.Widget | None = None

        self._build_layout()
        self._bind_keyboard_flow()
        self._set_empty_summary()
        self.root.after_idle(self.room_entries["Room Name"].focus_set)

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("App.TFrame", background=WINDOW_BG)
        style.configure("Card.TFrame", background=PANEL_BG)
        style.configure("Brand.TFrame", background=NAVY)
        style.configure(
            "TLabel",
            background=WINDOW_BG,
            foreground=TEXT,
            font=("TkDefaultFont", 9),
        )
        style.configure(
            "Card.TLabel",
            background=PANEL_BG,
            foreground=TEXT,
            font=("TkDefaultFont", 8),
        )
        style.configure(
            "BrandTitle.TLabel",
            background=NAVY,
            foreground=PANEL_BG,
            font=("TkDefaultFont", 15, "bold"),
        )
        style.configure(
            "BrandSubtitle.TLabel",
            background=NAVY,
            foreground="#DBEAFE",
            font=("TkDefaultFont", 8),
        )
        style.configure(
            "Card.TLabelframe",
            background=PANEL_BG,
            bordercolor=PANEL_BORDER,
            borderwidth=1,
            relief="solid",
        )
        style.configure(
            "Card.TLabelframe.Label",
            background=PANEL_BG,
            foreground=NAVY,
            font=("TkDefaultFont", 9, "bold"),
        )
        style.configure(
            "TEntry",
            fieldbackground=PANEL_BG,
            foreground=TEXT,
            bordercolor=PANEL_BORDER,
            insertcolor=TEXT,
        )
        style.configure(
            "TCombobox",
            fieldbackground=PANEL_BG,
            background=PANEL_BG,
            foreground=TEXT,
            bordercolor=PANEL_BORDER,
            arrowcolor=NAVY,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", PANEL_BG), ("disabled", "#F8FAFC")],
            foreground=[("disabled", MUTED_TEXT)],
            selectbackground=[("readonly", PANEL_BG)],
            selectforeground=[("readonly", TEXT)],
        )
        style.configure(
            "Card.TCheckbutton",
            background=PANEL_BG,
            foreground=TEXT,
            font=("TkDefaultFont", 9),
        )
        style.map(
            "Card.TCheckbutton",
            background=[("active", PANEL_BG)],
            foreground=[("active", NAVY)],
        )
        style.configure(
            "Primary.TButton",
            background=PRIMARY,
            foreground=PANEL_BG,
            bordercolor=PRIMARY,
            focuscolor="#93C5FD",
            padding=(9, 2),
            font=("TkDefaultFont", 9, "bold"),
        )
        style.map(
            "Primary.TButton",
            background=[
                ("disabled", "#BFDBFE"),
                ("pressed", "#1D4ED8"),
                ("active", "#1D4ED8"),
            ],
            foreground=[("disabled", "#F8FAFC")],
        )
        style.configure(
            "Secondary.TButton",
            background=SECONDARY,
            foreground=TEXT,
            bordercolor=PANEL_BORDER,
            focuscolor="#93C5FD",
            padding=(9, 2),
            font=("TkDefaultFont", 9, "bold"),
        )
        style.map(
            "Secondary.TButton",
            background=[
                ("disabled", "#F1F5F9"),
                ("pressed", "#CBD5E1"),
                ("active", "#CBD5E1"),
            ],
            foreground=[("disabled", MUTED_TEXT)],
        )
        style.configure(
            "Rooms.Treeview",
            background=PANEL_BG,
            fieldbackground=PANEL_BG,
            foreground=TEXT,
            bordercolor=PANEL_BORDER,
            rowheight=22,
            font=("TkDefaultFont", 9),
        )
        style.map(
            "Rooms.Treeview",
            background=[("selected", PRIMARY)],
            foreground=[("selected", PANEL_BG)],
        )
        style.configure(
            "Rooms.Treeview.Heading",
            background=SECONDARY,
            foreground=NAVY,
            font=("TkDefaultFont", 9, "bold"),
            relief="flat",
        )
        style.map(
            "Rooms.Treeview.Heading",
            background=[("active", PANEL_BORDER)],
        )
        style.configure(
            "QuoteValue.TLabel",
            background=PANEL_BG,
            foreground="#334155",
            font=("TkDefaultFont", 8, "bold"),
        )
        style.configure(
            "BidTotal.TFrame",
            background="#EFF6FF",
            bordercolor="#BFDBFE",
            borderwidth=1,
            relief="solid",
        )
        style.configure(
            "BidTotalLabel.TLabel",
            background="#EFF6FF",
            foreground=NAVY,
            font=("TkDefaultFont", 8, "bold"),
        )
        style.configure(
            "BidTotalValue.TLabel",
            background="#EFF6FF",
            foreground=NAVY,
            font=("TkDefaultFont", 9, "bold"),
        )
        style.configure("Status.TLabel", background=WINDOW_BG, foreground=TEXT)

    def _build_layout(self) -> None:
        brand = ttk.Frame(self.root, style="Brand.TFrame", padding=(16, 7))
        brand.grid(row=0, column=0, sticky="ew")
        brand.columnconfigure(0, weight=1)
        ttk.Label(
            brand,
            text="PAINT BID ESTIMATOR",
            style="BrandTitle.TLabel",
        ).grid(row=0, column=0, sticky="w")
        ttk.Label(
            brand,
            text="Residential Interior & Drywall Takeoff",
            style="BrandSubtitle.TLabel",
        ).grid(row=1, column=0, sticky="w", pady=(1, 0))
        swatches = tk.Canvas(
            brand,
            width=142,
            height=12,
            background=NAVY,
            borderwidth=0,
            highlightthickness=0,
            takefocus=0,
        )
        for index, color in enumerate(
            (PRIMARY, "#60A5FA", "#94A3B8", PANEL_BORDER, PANEL_BG)
        ):
            left = index * 28
            swatches.create_rectangle(
                left, 1, left + 24, 10, fill=color, outline=color
            )
        swatches.grid(row=0, column=1, rowspan=2, sticky="e", padx=(12, 0))

        content = ttk.Frame(self.root, padding=12, style="App.TFrame")
        content.grid(row=1, column=0, sticky="nsew")
        content.columnconfigure(0, weight=1, uniform="main")
        content.columnconfigure(1, weight=1, uniform="main")
        content.rowconfigure(1, weight=3)
        content.rowconfigure(2, weight=2)

        project = ttk.LabelFrame(
            content, text="Project & Rates", padding=(8, 2), style="Card.TLabelframe"
        )
        project.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 3))
        for column in range(3):
            project.columnconfigure(column, weight=1, uniform="rates")
        project_fields = (
            ("Project / Client Name", self.project_name),
            ("Primer Cost per Gallon (USD/gal)", self.primer_price),
            ("Finish Paint Cost per Gallon (USD/gal)", self.finish_price),
            ("5-Gallon Bucket Discount (USD/bucket)", self.bucket_discount),
            ("Labor Rate per Hour (USD/hr)", self.labor_rate),
            ("Waste / Contingency Factor (%)", self.waste_percent),
        )
        self.project_field_widgets: dict[str, ttk.Entry] = {}
        for index, (label, variable) in enumerate(project_fields):
            field = ttk.Frame(project, style="Card.TFrame")
            field.grid(
                row=index // 3,
                column=index % 3,
                sticky="ew",
                padx=6,
                pady=1,
            )
            field.columnconfigure(0, weight=1)
            ttk.Label(field, text=label, style="Card.TLabel").grid(
                row=0, column=0, sticky="w"
            )
            entry = ttk.Entry(field, textvariable=variable)
            entry.grid(row=1, column=0, sticky="ew", pady=(0, 0))
            self.project_field_widgets[label] = entry
            self.project_entries.append(entry)

        details = ttk.LabelFrame(
            content, text="Room Details", padding=(8, 0), style="Card.TLabelframe"
        )
        details.grid(row=1, column=0, sticky="nsew", padx=(0, 4), pady=(0, 0))
        details.columnconfigure(1, weight=1)
        room_fields = (
            ("Room Name", self.room_name, "entry"),
            ("Length (ft)", self.length, "entry"),
            ("Width (ft)", self.width, "entry"),
            ("Ceiling Height (ft)", self.height, "entry"),
            ("Include Ceiling", self.include_ceiling, "check"),
            ("Surface Condition", self.surface_condition, "surface"),
            ("Finish Coats", self.finish_coats, "coats"),
            ("Standard Doors Count", self.doors, "entry"),
            ("Standard Windows Count", self.windows, "entry"),
            ("Baseboard / Trim Linear Feet (ft)", self.trim_length, "entry"),
            ("Paint Trim", self.paint_trim, "check"),
        )
        self.room_widgets: list[tk.Widget] = []
        for row, (label, variable, kind) in enumerate(room_fields):
            if kind not in ("check",):
                ttk.Label(details, text=label, style="Card.TLabel").grid(
                    row=row,
                    column=0,
                    sticky="w",
                    padx=(2, 8),
                    pady=0,
                )
            if kind == "entry":
                widget = ttk.Entry(details, textvariable=variable)
                self.room_entries[label] = widget
            elif kind == "check":
                widget = ttk.Checkbutton(
                    details,
                    text=label,
                    variable=variable,
                    style="Card.TCheckbutton",
                )
            elif kind == "surface":
                widget = ttk.Combobox(
                    details,
                    textvariable=variable,
                    values=(REPAINT, NEW_DRYWALL),
                    state="readonly",
                )
            else:
                widget = ttk.Combobox(
                    details,
                    textvariable=variable,
                    values=("1", "2", "3"),
                    state="readonly",
                    width=8,
                )
            widget.grid(row=row, column=1, sticky="ew", pady=0)
            self.room_widgets.append(widget)

        room_actions = ttk.Frame(details)
        room_actions.grid(
            row=len(room_fields), column=0, columnspan=2, sticky="ew", pady=(0, 0)
        )
        room_actions.columnconfigure((0, 1), weight=1)
        room_actions.configure(style="Card.TFrame")
        self.add_button = ttk.Button(
            room_actions,
            text="Add Room",
            command=self.add_room,
            style="Primary.TButton",
        )
        self.add_button.grid(row=0, column=0, sticky="ew", padx=(0, 4))
        self.edit_button = ttk.Button(
            room_actions,
            text="Edit Room",
            command=self.edit_room,
            state="disabled",
            style="Secondary.TButton",
        )
        self.edit_button.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        rooms_frame = ttk.LabelFrame(
            content, text="Rooms", padding=(8, 3), style="Card.TLabelframe"
        )
        rooms_frame.grid(row=1, column=1, sticky="nsew", padx=(4, 0), pady=(0, 5))
        rooms_frame.rowconfigure(0, weight=1)
        rooms_frame.columnconfigure(0, weight=1)
        columns = (
            "room_name",
            "length",
            "width",
            "height",
            "total_area",
        )
        self.tree = ttk.Treeview(
            rooms_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            style="Rooms.Treeview",
        )
        self.tree.tag_configure("room-even", background=PANEL_BG)
        self.tree.tag_configure("room-odd", background="#F8FAFC")
        headings = (
            ("room_name", "Room Name", 150),
            ("length", "Length (ft)", 90),
            ("width", "Width (ft)", 90),
            ("height", "Ceiling Height (ft)", 125),
            ("total_area", "Total Paintable Area (sq ft)", 190),
        )
        for column, heading, width in headings:
            self.tree.heading(column, text=heading)
            self.tree.column(column, width=width, minwidth=60, anchor="w")
        scrollbar = ttk.Scrollbar(rooms_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_selection)
        self.remove_button = ttk.Button(
            rooms_frame,
            text="Remove Room",
            command=self.remove_room,
            state="disabled",
            style="Secondary.TButton",
        )
        self.remove_button.grid(row=1, column=0, sticky="w", pady=(3, 0))

        summary = ttk.LabelFrame(
            content, text="Quote Summary", padding=(8, 0), style="Card.TLabelframe"
        )
        summary.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(0, 0))
        for column in range(4):
            summary.columnconfigure(column, weight=1, uniform="summary")
        summary_fields = (
            ("Gross Wall Area (sq ft)", "gross_wall"),
            ("Opening Deductions (sq ft)", "deductions"),
            ("Net Paintable Wall Area (sq ft)", "net_wall"),
            ("Ceiling Area (sq ft)", "ceiling"),
            ("Total Paintable Area (sq ft)", "total_area"),
            ("Primer (gal)", "primer_gallons"),
            ("Finish Paint (gal)", "finish_gallons"),
            ("Finish 5-Gallon Buckets (count)", "buckets"),
            ("Finish Single Gallons (count)", "singles"),
            ("Primer Material Cost (USD)", "primer_cost"),
            ("Finish Material Cost (USD)", "finish_cost"),
            ("Total Material Cost (USD)", "material_cost"),
            ("Total Labor Hours (hr)", "labor_hours"),
            ("Labor Cost (USD)", "labor_cost"),
            ("Bid Total (USD)", "bid_total"),
        )
        for index, (label, key) in enumerate(summary_fields):
            bid_total = key == "bid_total"
            field = ttk.Frame(
                summary,
                style="BidTotal.TFrame" if bid_total else "Card.TFrame",
                padding=(4, 0) if bid_total else 0,
            )
            field.grid(
                row=index // 4,
                column=index % 4,
                sticky="nsew",
                padx=6,
                pady=0,
            )
            label_style = "BidTotalLabel.TLabel" if bid_total else "Card.TLabel"
            value_style = "BidTotalValue.TLabel" if bid_total else "QuoteValue.TLabel"
            ttk.Label(field, text=label, wraplength=230, style=label_style).grid(
                row=0, column=0, sticky="w"
            )
            value = tk.StringVar()
            self.summary_vars[key] = value
            ttk.Label(field, textvariable=value, style=value_style).grid(
                row=1, column=0, sticky="w", pady=(0, 0)
            )

        actions = ttk.Frame(content, style="App.TFrame")
        actions.grid(row=3, column=0, columnspan=2, sticky="ew")
        self.calculate_button = ttk.Button(
            actions,
            text="Calculate",
            command=self.calculate,
            style="Primary.TButton",
        )
        self.calculate_button.pack(side="left", padx=(0, 6))
        self.export_csv_button = ttk.Button(
            actions,
            text="Export CSV",
            command=self.export_csv,
            state="disabled",
            style="Secondary.TButton",
        )
        self.export_csv_button.pack(side="left", padx=(0, 6))
        self.export_text_button = ttk.Button(
            actions,
            text="Export Text",
            command=self.export_text,
            state="disabled",
            style="Secondary.TButton",
        )
        self.export_text_button.pack(side="left", padx=(0, 10))
        self.status_label = ttk.Label(
            actions, textvariable=self.status, anchor="w", style="Status.TLabel"
        )
        self.status_label.pack(side="left", fill="x", expand=True)
        self._refresh_action_states()

    def _bind_keyboard_flow(self) -> None:
        self.tab_order = (
            self.project_entries
            + self.room_widgets
            + [
                self.tree,
                self.add_button,
                self.edit_button,
                self.remove_button,
                self.calculate_button,
                self.export_csv_button,
                self.export_text_button,
            ]
        )
        self.root.bind_all("<Tab>", self._focus_next)
        self.root.bind_all("<Shift-Tab>", self._focus_previous)
        self.root.bind_all("<ISO_Left_Tab>", self._focus_previous)
        for entry in self.room_entries.values():
            entry.bind("<Return>", self._room_entry_return)
        for button, command in (
            (self.add_button, self.add_room),
            (self.edit_button, self.edit_room),
            (self.remove_button, self.remove_room),
            (self.calculate_button, self.calculate),
            (self.export_csv_button, self.export_csv),
            (self.export_text_button, self.export_text),
        ):
            button.bind("<Return>", lambda event, action=command: self._activate(action))

    def _focus_next(self, _event: tk.Event) -> str:
        current = self.root.focus_get()
        if current == self.room_entries["Room Name"]:
            index = self.tab_order.index(current)
        else:
            index = self.tab_order.index(current) if current in self.tab_order else -1
        self.tab_order[(index + 1) % len(self.tab_order)].focus_set()
        return "break"

    def _focus_previous(self, _event: tk.Event) -> str:
        current = self.root.focus_get()
        index = self.tab_order.index(current) if current in self.tab_order else 0
        self.tab_order[(index - 1) % len(self.tab_order)].focus_set()
        return "break"

    @staticmethod
    def _activate(command) -> str:
        command()
        return "break"

    def _room_entry_return(self, _event: tk.Event) -> str:
        if self._selected_room_id() is None:
            self.add_room()
        else:
            self.edit_room()
        return "break"

    def _selected_room_id(self) -> str | None:
        selection = self.tree.selection()
        return selection[0] if selection else None

    def _room_index(self, room_id: str) -> int | None:
        try:
            return self.room_ids.index(room_id)
        except ValueError:
            return None

    def _on_tree_selection(self, _event: tk.Event | None = None) -> None:
        room_id = self._selected_room_id()
        selected = room_id is not None
        self.edit_button.configure(state="normal" if selected else "disabled")
        self.remove_button.configure(state="normal" if selected else "disabled")
        if room_id is not None:
            index = self._room_index(room_id)
            if index is not None:
                self._load_room(self.rooms[index])

    def _load_room(self, room: RoomInput) -> None:
        self.room_name.set(room.name)
        self.length.set(f"{room.length_ft:g}")
        self.width.set(f"{room.width_ft:g}")
        self.height.set(f"{room.ceiling_height_ft:g}")
        self.include_ceiling.set(room.include_ceiling)
        self.surface_condition.set(room.surface_condition)
        self.finish_coats.set(str(room.finish_coats))
        self.doors.set(str(room.standard_doors))
        self.windows.set(str(room.standard_windows))
        self.trim_length.set(f"{room.trim_linear_ft or 0:g}")
        self.paint_trim.set(room.paint_trim)

    def _clear_room_form(self) -> None:
        self.room_name.set("")
        self.length.set("")
        self.width.set("")
        self.height.set("")
        self.include_ceiling.set(False)
        self.surface_condition.set(REPAINT)
        self.finish_coats.set("2")
        self.doors.set("0")
        self.windows.set("0")
        self.trim_length.set("0")
        self.paint_trim.set(False)

    def _settings_from_form(self) -> ProjectSettings:
        primer = self._read_nonnegative_float(
            "Primer Cost per Gallon (USD/gal)",
            self.primer_price.get(),
            "Primer Cost per Gallon (USD/gal) must be a number 0 or greater (USD/gal).",
        )
        finish = self._read_nonnegative_float(
            "Finish Paint Cost per Gallon (USD/gal)",
            self.finish_price.get(),
            "Finish Paint Cost per Gallon (USD/gal) must be a number 0 or greater (USD/gal).",
        )
        discount = self._read_nonnegative_float(
            "5-Gallon Bucket Discount (USD/bucket)",
            self.bucket_discount.get(),
            "5-Gallon Bucket Discount (USD/bucket) must be a number 0 or greater (USD/bucket).",
        )
        if discount > 5 * finish:
            raise FormValidationError(
                "5-Gallon Bucket Discount (USD/bucket) must not exceed "
                "5 times the Finish Paint Cost per Gallon (USD/gal).",
                self.project_field_widgets["5-Gallon Bucket Discount (USD/bucket)"],
            )
        labor = self._read_nonnegative_float(
            "Labor Rate per Hour (USD/hr)",
            self.labor_rate.get(),
            "Labor Rate per Hour (USD/hr) must be a number 0 or greater (USD/hr).",
        )
        waste = self._read_nonnegative_float(
            "Waste / Contingency Factor (%)",
            self.waste_percent.get(),
            "Waste / Contingency Factor (%) must be between 0% and 100%.",
        )
        if waste > 100:
            raise FormValidationError(
                "Waste / Contingency Factor (%) must be between 0% and 100%.",
                self.project_field_widgets["Waste / Contingency Factor (%)"],
            )
        return ProjectSettings(
            project_name=self.project_name.get(),
            primer_cost_per_gallon=primer,
            finish_paint_cost_per_gallon=finish,
            bucket_discount=discount,
            labor_rate_per_hour=labor,
            waste_percent=waste,
        )

    def _read_nonnegative_float(
        self, label: str, raw: str, message: str
    ) -> float:
        widget = self.project_field_widgets[label]
        try:
            value = float(raw.strip())
        except ValueError:
            raise FormValidationError(message, widget) from None
        if not math.isfinite(value) or value < 0:
            raise FormValidationError(message, widget)
        return value

    def _room_from_form(self) -> RoomInput:
        name = self.room_name.get()
        if not name.strip():
            raise FormValidationError(
                "Room Name is required. Enter a room name.",
                self.room_entries["Room Name"],
            )
        length = self._read_positive_dimension("Length (ft)", self.length.get())
        width = self._read_positive_dimension("Width (ft)", self.width.get())
        height = self._read_positive_dimension(
            "Ceiling Height (ft)", self.height.get()
        )
        if self.surface_condition.get() not in (REPAINT, NEW_DRYWALL):
            raise FormValidationError(
                "Surface Condition must be Repaint (Good Condition) or "
                "New Drywall / Bare Patch.",
                next(widget for widget in self.room_widgets if isinstance(widget, ttk.Combobox)),
            )
        try:
            coats = int(self.finish_coats.get())
        except ValueError:
            coats = 0
        if coats not in (1, 2, 3):
            raise FormValidationError(
                "Finish Coats must be 1, 2, or 3. Enter a whole number.",
                self.room_widgets[6],
            )
        doors = self._read_whole_count(
            "Standard Doors Count", self.doors.get()
        )
        windows = self._read_whole_count(
            "Standard Windows Count", self.windows.get()
        )
        trim_raw = self.trim_length.get().strip()
        if trim_raw:
            try:
                trim_length = float(trim_raw)
            except ValueError:
                raise FormValidationError(
                    "Baseboard / Trim Linear Feet (ft) must be a non-negative number of feet.",
                    self.room_entries["Baseboard / Trim Linear Feet (ft)"],
                ) from None
            if not math.isfinite(trim_length):
                raise FormValidationError(
                    "Baseboard / Trim Linear Feet (ft) must be a non-negative number of feet.",
                    self.room_entries["Baseboard / Trim Linear Feet (ft)"],
                )
            if trim_length < 0:
                raise FormValidationError(
                    "Baseboard / Trim Linear Feet (ft) must be 0 or greater. "
                    "Enter a non-negative number of feet.",
                    self.room_entries["Baseboard / Trim Linear Feet (ft)"],
                )
        else:
            trim_length = 0.0
        return RoomInput(
            name=name,
            length_ft=length,
            width_ft=width,
            ceiling_height_ft=height,
            include_ceiling=self.include_ceiling.get(),
            surface_condition=self.surface_condition.get(),
            finish_coats=coats,
            standard_doors=doors,
            standard_windows=windows,
            trim_linear_ft=trim_length,
            paint_trim=self.paint_trim.get(),
        )

    def _read_positive_dimension(self, label: str, raw: str) -> float:
        messages = {
            "Length (ft)": (
                "Length (ft) must be greater than 0. Enter a positive number of feet."
            ),
            "Width (ft)": (
                "Width (ft) must be greater than 0. Enter a positive number of feet."
            ),
            "Ceiling Height (ft)": (
                "Ceiling Height (ft) must be greater than 0. "
                "Enter a positive number of feet."
            ),
        }
        try:
            value = float(raw.strip())
        except ValueError:
            raise FormValidationError(messages[label], self.room_entries[label]) from None
        if not math.isfinite(value) or value <= 0:
            raise FormValidationError(messages[label], self.room_entries[label])
        return value

    def _read_whole_count(self, label: str, raw: str) -> int:
        messages = {
            "Standard Doors Count": (
                "Standard Doors Count must be 0 or greater. Enter a whole number."
            ),
            "Standard Windows Count": (
                "Standard Windows Count must be 0 or greater. Enter a whole number."
            ),
        }
        try:
            value = int(raw.strip())
        except ValueError:
            raise FormValidationError(messages[label], self.room_entries[label]) from None
        if value < 0:
            raise FormValidationError(messages[label], self.room_entries[label])
        return value

    def _validate_candidate(
        self, settings: ProjectSettings, candidate_rooms: list[RoomInput]
    ) -> ProjectResult | None:
        try:
            return calculate_project(settings, candidate_rooms)
        except ValueError as error:
            self._report_estimator_error(str(error))
            return None

    def _report_estimator_error(self, message: str) -> None:
        field_to_widget = (
            ("Room Name", self.room_entries["Room Name"]),
            ("Length", self.room_entries["Length (ft)"]),
            ("Width", self.room_entries["Width (ft)"]),
            ("Ceiling Height", self.room_entries["Ceiling Height (ft)"]),
            ("Standard Doors Count", self.room_entries["Standard Doors Count"]),
            ("Standard Windows Count", self.room_entries["Standard Windows Count"]),
            ("Baseboard / Trim Linear Feet", self.room_entries["Baseboard / Trim Linear Feet (ft)"]),
            ("Primer Cost per Gallon", self.project_field_widgets["Primer Cost per Gallon (USD/gal)"]),
            ("Finish Paint Cost per Gallon", self.project_field_widgets["Finish Paint Cost per Gallon (USD/gal)"]),
            ("5-Gallon Bucket Discount", self.project_field_widgets["5-Gallon Bucket Discount (USD/bucket)"]),
            ("Labor Rate per Hour", self.project_field_widgets["Labor Rate per Hour (USD/hr)"]),
            ("Waste / Contingency Factor", self.project_field_widgets["Waste / Contingency Factor (%)"]),
        )
        widget = next(
            (candidate for prefix, candidate in field_to_widget if message.startswith(prefix)),
            self.project_entries[0],
        )
        self._show_message(message, widget)

    def _handle_validation(self, error: FormValidationError) -> None:
        self._show_message(str(error), error.widget)

    def _show_message(self, message: str, widget: tk.Widget | None = None) -> None:
        self.status.set(message)
        self._status_widget = widget
        if widget is not None:
            widget.focus_set()
            if isinstance(widget, ttk.Entry):
                widget.selection_range(0, tk.END)

    def _clear_message(self) -> None:
        self.status.set("")
        self._status_widget = None

    def add_room(self) -> None:
        try:
            settings = self._settings_from_form()
            room = self._room_from_form()
        except FormValidationError as error:
            self._handle_validation(error)
            return
        if room.name.strip().casefold() in {
            current.name.strip().casefold() for current in self.rooms
        }:
            self._show_message(
                "Room Name must be unique. Enter a different room name.",
                self.room_entries["Room Name"],
            )
            return
        candidate = self.rooms + [room]
        result = self._validate_candidate(settings, candidate)
        if result is None:
            return
        room_id = f"room-{self.next_room_id}"
        self.next_room_id += 1
        self.rooms = candidate
        self.room_ids.append(room_id)
        self._refresh_tree(result)
        self._clear_room_form()
        self._refresh_quote(result)
        self._refresh_action_states()
        self._show_result_message(result, "Room added.")
        self.room_entries["Room Name"].focus_set()

    def edit_room(self) -> None:
        room_id = self._selected_room_id()
        index = self._room_index(room_id) if room_id else None
        if index is None:
            return
        try:
            settings = self._settings_from_form()
            room = self._room_from_form()
        except FormValidationError as error:
            self._handle_validation(error)
            return
        if room.name.strip().casefold() in {
            current.name.strip().casefold()
            for room_index, current in enumerate(self.rooms)
            if room_index != index
        }:
            self._show_message(
                "Room Name must be unique. Enter a different room name.",
                self.room_entries["Room Name"],
            )
            return
        candidate = list(self.rooms)
        candidate[index] = room
        result = self._validate_candidate(settings, candidate)
        if result is None:
            return
        self.rooms = candidate
        self._refresh_tree(result, selected_id=room_id)
        self._load_room(room)
        self._refresh_quote(result)
        self._refresh_action_states()
        self._show_result_message(result, "Room updated.")
        self.room_entries["Room Name"].focus_set()

    def remove_room(self) -> None:
        room_id = self._selected_room_id()
        index = self._room_index(room_id) if room_id else None
        if index is None:
            return
        room_name = self.rooms[index].name
        confirmed = messagebox.askyesno(
            "Remove Room",
            f"Remove the selected room '{room_name}'?",
            icon="warning",
            default="no",
            parent=self.root,
        )
        if not confirmed:
            return
        try:
            settings = self._settings_from_form()
        except FormValidationError as error:
            self._handle_validation(error)
            return
        remaining = self.rooms[:index] + self.rooms[index + 1 :]
        result = self._validate_candidate(settings, remaining)
        if result is None:
            return
        del self.rooms[index]
        del self.room_ids[index]
        selected_id = None
        if self.rooms:
            selected_index = min(index, len(self.rooms) - 1)
            selected_id = self.room_ids[selected_index]
            self.tree.selection_set(selected_id)
            self.tree.focus(selected_id)
            self._load_room(self.rooms[selected_index])
        else:
            self.tree.selection_remove(self.tree.selection())
            self._clear_room_form()
        self._refresh_tree(result, selected_id=selected_id)
        self._refresh_quote(result)
        self._refresh_action_states()
        self._show_result_message(result, "Room removed.")
        if not self.rooms:
            self.room_entries["Room Name"].focus_set()

    def calculate(self) -> None:
        try:
            settings = self._settings_from_form()
        except FormValidationError as error:
            self._handle_validation(error)
            return
        result = self._validate_candidate(settings, list(self.rooms))
        if result is None:
            return
        self._refresh_quote(result)
        self._show_result_message(result, "Quote calculated.")

    def _refresh_tree(
        self, result: ProjectResult, selected_id: str | None = None
    ) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)
        for index, (room_id, room_result) in enumerate(
            zip(self.room_ids, result.rooms)
        ):
            room = room_result.room
            self.tree.insert(
                "",
                "end",
                iid=room_id,
                values=(
                    room.name,
                    f"{room.length_ft:.2f} ft",
                    f"{room.width_ft:.2f} ft",
                    f"{room.ceiling_height_ft:.2f} ft",
                    f"{room_result.total_paintable_area_sq_ft:.2f} sq ft",
                ),
                tags=("room-even" if index % 2 == 0 else "room-odd",),
            )
        if selected_id and selected_id in self.room_ids:
            self.tree.selection_set(selected_id)
            self.tree.focus(selected_id)
            self._on_tree_selection()

    def _set_empty_summary(self) -> None:
        values = {
            "gross_wall": "0.00 sq ft",
            "deductions": "0.00 sq ft",
            "net_wall": "0.00 sq ft",
            "ceiling": "0.00 sq ft",
            "total_area": "0.00 sq ft",
            "primer_gallons": "0 gal",
            "finish_gallons": "0 gal",
            "buckets": "0 buckets",
            "singles": "0 gal",
            "primer_cost": "$0.00 USD",
            "finish_cost": "$0.00 USD",
            "material_cost": "$0.00 USD",
            "labor_hours": "0.00 hr",
            "labor_cost": "$0.00 USD",
            "bid_total": "$0.00 USD",
        }
        for key, value in values.items():
            self.summary_vars[key].set(value)

    def _refresh_quote(self, result: ProjectResult) -> None:
        values = {
            "gross_wall": f"{result.gross_wall_area_sq_ft:.2f} sq ft",
            "deductions": f"{result.opening_deductions_sq_ft:.2f} sq ft",
            "net_wall": f"{result.net_wall_area_sq_ft:.2f} sq ft",
            "ceiling": f"{result.ceiling_area_sq_ft:.2f} sq ft",
            "total_area": f"{result.total_paintable_area_sq_ft:.2f} sq ft",
            "primer_gallons": f"{result.primer_gallons} gal",
            "finish_gallons": f"{result.finish_gallons} gal",
            "buckets": f"{result.finish_buckets} buckets",
            "singles": f"{result.finish_single_gallons} gal",
            "primer_cost": f"${result.primer_material_cost:.2f} USD",
            "finish_cost": f"${result.finish_material_cost:.2f} USD",
            "material_cost": f"${result.total_material_cost:.2f} USD",
            "labor_hours": f"{result.labor_hours:.2f} hr",
            "labor_cost": f"${result.labor_cost:.2f} USD",
            "bid_total": f"${result.bid_total:.2f} USD",
        }
        for key, value in values.items():
            self.summary_vars[key].set(value)

    def _refresh_action_states(self) -> None:
        state = "normal" if self.rooms else "disabled"
        self.export_csv_button.configure(state=state)
        self.export_text_button.configure(state=state)
        selected = self._selected_room_id() is not None
        self.edit_button.configure(state="normal" if selected else "disabled")
        self.remove_button.configure(state="normal" if selected else "disabled")

    def _show_result_message(self, result: ProjectResult, default: str) -> None:
        warning = next(
            (
                room
                for room in result.rooms
                if room.opening_deductions_exceed_gross
            ),
            None,
        )
        if warning is None:
            self._show_message(default)
            return
        self._show_message(
            "Opening deductions "
            f"({warning.opening_deductions_sq_ft:.2f} sq ft) exceed Gross Wall Area "
            f"({warning.gross_wall_area_sq_ft:.2f} sq ft). Net Paintable Wall Area "
            "is set to 0.00 sq ft."
        )

    def _prepare_export(self) -> ProjectResult | None:
        try:
            settings = self._settings_from_form()
        except FormValidationError as error:
            self._handle_validation(error)
            return None
        return self._validate_candidate(settings, list(self.rooms))

    def export_csv(self) -> None:
        result = self._prepare_export()
        if result is None:
            return
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Export Client Quote as CSV",
            filetypes=(("CSV files", "*.csv"), ("All files", "*")),
            defaultextension="",
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8", newline="") as output:
                writer = csv.DictWriter(output, fieldnames=CSV_HEADER)
                writer.writeheader()
                for room_result in result.rooms:
                    writer.writerow(self._csv_room_row(result, room_result))
                writer.writerow(self._csv_project_row(result))
        except OSError as error:
            self._show_message(f"Could not write CSV file: {error}")
            messagebox.showerror(
                "Export Failed", f"Could not write CSV file:\n{error}", parent=self.root
            )
            return
        self._show_result_message(result, f"CSV quote exported to {path}.")

    def _csv_common_values(self, result: ProjectResult) -> dict[str, str]:
        settings = result.settings
        project_name = settings.project_name.strip() or "Unnamed Project"
        return {
            "Project Name": project_name,
            "Primer Cost per Gallon (USD/gal)": f"{settings.primer_cost_per_gallon:.2f}",
            "Finish Paint Cost per Gallon (USD/gal)": (
                f"{settings.finish_paint_cost_per_gallon:.2f}"
            ),
            "Finish 5-Gallon Bucket Discount (USD/bucket)": (
                f"{settings.bucket_discount:.2f}"
            ),
            "Labor Rate (USD/hr)": f"{settings.labor_rate_per_hour:.2f}",
            "Waste Factor (%)": f"{settings.waste_percent:.1f}",
        }

    def _csv_room_row(
        self, project: ProjectResult, room_result
    ) -> dict[str, str]:
        room = room_result.room
        row = {field: "" for field in CSV_HEADER}
        row.update(self._csv_common_values(project))
        row.update(
            {
                "Record Type": "Room",
                "Room Name": room.name,
                "Length (ft)": f"{room.length_ft:.2f}",
                "Width (ft)": f"{room.width_ft:.2f}",
                "Ceiling Height (ft)": f"{room.ceiling_height_ft:.2f}",
                "Include Ceiling": "Yes" if room.include_ceiling else "No",
                "Surface Condition": room.surface_condition,
                "Finish Coats (count)": str(room.finish_coats),
                "Standard Doors (count)": str(room.standard_doors),
                "Standard Windows (count)": str(room.standard_windows),
                "Trim Linear Feet (ft)": f"{(room.trim_linear_ft or 0):.2f}",
                "Paint Trim": "Yes" if room.paint_trim else "No",
                "Gross Wall Area (sq ft)": f"{room_result.gross_wall_area_sq_ft:.2f}",
                "Opening Deductions (sq ft)": (
                    f"{room_result.opening_deductions_sq_ft:.2f}"
                ),
                "Net Wall Area (sq ft)": f"{room_result.net_wall_area_sq_ft:.2f}",
                "Ceiling Area (sq ft)": f"{room_result.ceiling_area_sq_ft:.2f}",
                "Total Paintable Area (sq ft)": (
                    f"{room_result.total_paintable_area_sq_ft:.2f}"
                ),
                "Primer Gallons (gal)": str(room_result.primer_gallons),
                "Finish Gallons (gal)": str(room_result.finish_gallons),
                "Room Labor Hours (hr)": f"{room_result.labor_hours:.2f}",
                "Room Labor Cost (USD)": f"{room_result.labor_cost:.2f}",
            }
        )
        return row

    def _csv_project_row(self, result: ProjectResult) -> dict[str, str]:
        row = {field: "" for field in CSV_HEADER}
        row.update(self._csv_common_values(result))
        row.update(
            {
                "Record Type": "Project Total",
                "Project Gross Wall Area (sq ft)": f"{result.gross_wall_area_sq_ft:.2f}",
                "Project Opening Deductions (sq ft)": (
                    f"{result.opening_deductions_sq_ft:.2f}"
                ),
                "Project Net Wall Area (sq ft)": f"{result.net_wall_area_sq_ft:.2f}",
                "Project Ceiling Area (sq ft)": f"{result.ceiling_area_sq_ft:.2f}",
                "Project Total Paintable Area (sq ft)": (
                    f"{result.total_paintable_area_sq_ft:.2f}"
                ),
                "Project Primer Gallons (gal)": str(result.primer_gallons),
                "Project Finish Gallons (gal)": str(result.finish_gallons),
                "Finish 5-Gallon Buckets (count)": str(result.finish_buckets),
                "Finish Single Gallons (count)": str(result.finish_single_gallons),
                "Primer Material Cost (USD)": f"{result.primer_material_cost:.2f}",
                "Finish Material Cost (USD)": f"{result.finish_material_cost:.2f}",
                "Total Material Cost (USD)": f"{result.total_material_cost:.2f}",
                "Total Labor Hours (hr)": f"{result.labor_hours:.2f}",
                "Labor Cost (USD)": f"{result.labor_cost:.2f}",
                "Bid Total (USD)": f"{result.bid_total:.2f}",
            }
        )
        return row

    def export_text(self) -> None:
        result = self._prepare_export()
        if result is None:
            return
        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Export Client Quote as Text",
            filetypes=(("Text files", "*.txt"), ("All files", "*")),
            defaultextension="",
        )
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8", newline="") as output:
                output.write(self._text_quote(result))
        except OSError as error:
            self._show_message(f"Could not write text file: {error}")
            messagebox.showerror(
                "Export Failed", f"Could not write text file:\n{error}", parent=self.root
            )
            return
        self._show_result_message(result, f"Text quote exported to {path}.")

    def _text_quote(self, result: ProjectResult) -> str:
        settings = result.settings
        project_name = settings.project_name.strip() or "Unnamed Project"
        lines = [
            "PAINT BID ESTIMATOR - CLIENT QUOTE",
            f"Project: {project_name}",
            "",
            "PROJECT / RATE SETTINGS",
            f"Primer cost: ${settings.primer_cost_per_gallon:.2f} USD/gal",
            f"Finish paint cost: ${settings.finish_paint_cost_per_gallon:.2f} USD/gal",
            "Finish 5-gallon bucket discount: "
            f"${settings.bucket_discount:.2f} USD/bucket",
            f"Labor rate: ${settings.labor_rate_per_hour:.2f} USD/hr",
            f"Waste / contingency: {settings.waste_percent:.1f}%",
            "",
            "ROOM DETAILS",
        ]
        for index, room_result in enumerate(result.rooms):
            room = room_result.room
            lines.extend(
                [
                    f"Room: {room.name}",
                    "Dimensions: "
                    f"{room.length_ft:.2f} ft length x {room.width_ft:.2f} ft width x "
                    f"{room.ceiling_height_ft:.2f} ft ceiling height",
                    f"Include ceiling: {'Yes' if room.include_ceiling else 'No'}",
                    f"Surface condition: {room.surface_condition}",
                    f"Finish coats: {room.finish_coats} coats",
                    f"Standard doors: {room.standard_doors} doors",
                    f"Standard windows: {room.standard_windows} windows",
                    f"Trim painting: {'Yes' if room.paint_trim else 'No'}",
                    f"Trim length: {(room.trim_linear_ft or 0):.2f} linear ft",
                    f"Gross wall area: {room_result.gross_wall_area_sq_ft:.2f} sq ft",
                    "Opening deductions: "
                    f"{room_result.opening_deductions_sq_ft:.2f} sq ft",
                    f"Net paintable wall area: {room_result.net_wall_area_sq_ft:.2f} sq ft",
                    f"Ceiling area: {room_result.ceiling_area_sq_ft:.2f} sq ft",
                    "Total paintable area: "
                    f"{room_result.total_paintable_area_sq_ft:.2f} sq ft",
                    f"Primer required: {room_result.primer_gallons} gal",
                    f"Finish paint required: {room_result.finish_gallons} gal",
                    f"Room labor: {room_result.labor_hours:.2f} hr",
                    f"Room labor cost: ${room_result.labor_cost:.2f} USD",
                ]
            )
            if index < len(result.rooms) - 1:
                lines.append("")
        lines.extend(
            [
                "",
                "PROJECT TOTALS",
                f"Gross wall area: {result.gross_wall_area_sq_ft:.2f} sq ft",
                f"Opening deductions: {result.opening_deductions_sq_ft:.2f} sq ft",
                f"Net paintable wall area: {result.net_wall_area_sq_ft:.2f} sq ft",
                f"Ceiling area: {result.ceiling_area_sq_ft:.2f} sq ft",
                f"Total paintable area: {result.total_paintable_area_sq_ft:.2f} sq ft",
                f"Primer required: {result.primer_gallons} gal",
                f"Finish paint required: {result.finish_gallons} gal",
                f"Finish 5-gallon buckets: {result.finish_buckets} buckets",
                f"Finish single gallons: {result.finish_single_gallons} gal",
                f"Primer material cost: ${result.primer_material_cost:.2f} USD",
                f"Finish material cost: ${result.finish_material_cost:.2f} USD",
                f"Total material cost: ${result.total_material_cost:.2f} USD",
                f"Total labor: {result.labor_hours:.2f} hr",
                f"Labor cost: ${result.labor_cost:.2f} USD",
                f"BID TOTAL: ${result.bid_total:.2f} USD",
            ]
        )
        return "\n".join(lines) + "\n"


def main() -> None:
    root = tk.Tk()
    PaintBidEstimatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
