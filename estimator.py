"""Pure calculation engine for the Paint Bid Estimator."""

from dataclasses import dataclass, replace
import math
from typing import Sequence


REPAINT = "Repaint (Good Condition)"
NEW_DRYWALL = "New Drywall / Bare Patch"
SURFACE_CONDITIONS = (REPAINT, NEW_DRYWALL)


@dataclass(frozen=True)
class ProjectSettings:
    project_name: str = ""
    primer_cost_per_gallon: float = 28.00
    finish_paint_cost_per_gallon: float = 45.00
    bucket_discount: float = 15.00
    labor_rate_per_hour: float = 55.00
    waste_percent: float = 10.0


@dataclass(frozen=True)
class RoomInput:
    name: str
    length_ft: float
    width_ft: float
    ceiling_height_ft: float
    include_ceiling: bool = False
    surface_condition: str = REPAINT
    finish_coats: int = 2
    standard_doors: int = 0
    standard_windows: int = 0
    trim_linear_ft: float | None = 0.0
    paint_trim: bool = False


@dataclass(frozen=True)
class RoomResult:
    room: RoomInput
    gross_wall_area_sq_ft: float
    opening_deductions_sq_ft: float
    net_wall_area_sq_ft: float
    ceiling_area_sq_ft: float
    total_paintable_area_sq_ft: float
    primer_gallons: int
    finish_gallons: int
    labor_hours: float
    labor_cost: float
    opening_deductions_exceed_gross: bool


@dataclass(frozen=True)
class ProjectResult:
    settings: ProjectSettings
    rooms: tuple[RoomResult, ...]
    gross_wall_area_sq_ft: float
    opening_deductions_sq_ft: float
    net_wall_area_sq_ft: float
    ceiling_area_sq_ft: float
    total_paintable_area_sq_ft: float
    primer_gallons: int
    finish_gallons: int
    finish_buckets: int
    finish_single_gallons: int
    primer_material_cost: float
    finish_material_cost: float
    total_material_cost: float
    labor_hours: float
    labor_cost: float
    bid_total: float


def _number(value: object, field: str, unit: str, minimum: float = 0.0) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} must be a number greater than or equal to {minimum:g} {unit}.")
    number = float(value)
    if not math.isfinite(number) or number < minimum:
        raise ValueError(f"{field} must be a number greater than or equal to {minimum:g} {unit}.")
    return number


def _positive_dimension(value: object, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{field} (ft) must be greater than 0. Enter a positive number of feet.")
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f"{field} (ft) must be greater than 0. Enter a positive number of feet.")
    return number


def _whole_nonnegative(value: object, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{field} must be 0 or greater. Enter a whole number.")
    if value < 0:
        raise ValueError(f"{field} must be 0 or greater. Enter a whole number.")
    return value


def _validate_settings(settings: ProjectSettings) -> None:
    if not isinstance(settings, ProjectSettings):
        raise ValueError("Project settings are required.")
    if not isinstance(settings.project_name, str):
        raise ValueError("Project / Client Name must be text.")

    _number(settings.primer_cost_per_gallon, "Primer Cost per Gallon", "USD/gal")
    finish_price = _number(
        settings.finish_paint_cost_per_gallon,
        "Finish Paint Cost per Gallon",
        "USD/gal",
    )
    discount = _number(settings.bucket_discount, "5-Gallon Bucket Discount", "USD/bucket")
    if discount > 5 * finish_price:
        raise ValueError(
            "5-Gallon Bucket Discount (USD/bucket) must not exceed "
            "5 times the Finish Paint Cost per Gallon (USD/gal)."
        )
    _number(settings.labor_rate_per_hour, "Labor Rate per Hour", "USD/hr")
    waste = _number(settings.waste_percent, "Waste / Contingency Factor", "%")
    if waste > 100:
        raise ValueError("Waste / Contingency Factor (%) must be between 0% and 100%.")


def _validate_room(room: RoomInput) -> tuple[float, float, float, int, int, int, float]:
    if not isinstance(room, RoomInput):
        raise ValueError("Room input is required.")
    if not isinstance(room.name, str) or not room.name.strip():
        raise ValueError("Room Name is required. Enter a room name.")

    length = _positive_dimension(room.length_ft, "Length")
    width = _positive_dimension(room.width_ft, "Width")
    height = _positive_dimension(room.ceiling_height_ft, "Ceiling Height")
    doors = _whole_nonnegative(room.standard_doors, "Standard Doors Count")
    windows = _whole_nonnegative(room.standard_windows, "Standard Windows Count")
    if (
        isinstance(room.finish_coats, bool)
        or not isinstance(room.finish_coats, int)
        or room.finish_coats not in (1, 2, 3)
    ):
        raise ValueError("Finish Coats must be 1, 2, or 3. Enter a whole number.")
    coats = room.finish_coats

    if room.trim_linear_ft is None:
        trim_length = 0.0
    elif (
        isinstance(room.trim_linear_ft, bool)
        or not isinstance(room.trim_linear_ft, (int, float))
        or not math.isfinite(float(room.trim_linear_ft))
    ):
        raise ValueError(
            "Baseboard / Trim Linear Feet (ft) must be a non-negative number of feet."
        )
    elif room.trim_linear_ft < 0:
        raise ValueError(
            "Baseboard / Trim Linear Feet (ft) must be 0 or greater. "
            "Enter a non-negative number of feet."
        )
    else:
        trim_length = float(room.trim_linear_ft)

    if room.surface_condition not in SURFACE_CONDITIONS:
        raise ValueError(
            "Surface Condition must be Repaint (Good Condition) or New Drywall / Bare Patch."
        )
    if not isinstance(room.include_ceiling, bool):
        raise ValueError("Include Ceiling must be a boolean value.")
    if not isinstance(room.paint_trim, bool):
        raise ValueError("Paint Trim must be a boolean value.")
    return length, width, height, doors, windows, coats, trim_length


def calculate_room(room: RoomInput, settings: ProjectSettings) -> RoomResult:
    """Validate and calculate one room using the project's rates and waste factor."""
    _validate_settings(settings)
    length, width, height, doors, windows, coats, trim_length = _validate_room(room)

    gross_wall_area = 2 * (length + width) * height
    opening_deductions = doors * 21 + windows * 15
    deductions_exceed_gross = opening_deductions > gross_wall_area
    net_wall_area = max(0.0, gross_wall_area - opening_deductions)
    ceiling_area = length * width if room.include_ceiling else 0.0
    total_area = net_wall_area + ceiling_area
    waste_multiplier = 1 + settings.waste_percent / 100

    primer_gallons = 0
    primer_coats = 0
    if room.surface_condition == NEW_DRYWALL:
        primer_coats = 1
        primer_gallons = math.ceil(total_area / 350 * waste_multiplier)
    finish_gallons = math.ceil(total_area * coats / 375 * waste_multiplier)

    labor_hours = (
        total_area / 150 * (coats + primer_coats)
        + (1.0 if room.surface_condition == NEW_DRYWALL else 0.5)
        + (trim_length / 40 if room.paint_trim else 0.0)
    )
    labor_cost = labor_hours * settings.labor_rate_per_hour

    return RoomResult(
        room=replace(room, trim_linear_ft=trim_length),
        gross_wall_area_sq_ft=gross_wall_area,
        opening_deductions_sq_ft=opening_deductions,
        net_wall_area_sq_ft=net_wall_area,
        ceiling_area_sq_ft=ceiling_area,
        total_paintable_area_sq_ft=total_area,
        primer_gallons=primer_gallons,
        finish_gallons=finish_gallons,
        labor_hours=labor_hours,
        labor_cost=labor_cost,
        opening_deductions_exceed_gross=deductions_exceed_gross,
    )


def optimize_five_gallon_buckets(gallons: int) -> tuple[int, int]:
    """Return (five-gallon bucket count, single-gallon count) for a gallon total."""
    total = _whole_nonnegative(gallons, "Finish Gallons")
    return total // 5, total % 5


def calculate_project(
    settings: ProjectSettings,
    rooms: Sequence[RoomInput],
) -> ProjectResult:
    """Validate and aggregate committed rooms and project-level material and labor costs."""
    _validate_settings(settings)
    room_inputs = tuple(rooms)
    seen_names: set[str] = set()
    results: list[RoomResult] = []
    for room in room_inputs:
        _validate_room(room)
        normalized_name = room.name.strip().casefold()
        if normalized_name in seen_names:
            raise ValueError("Room Name must be unique. Enter a different room name.")
        seen_names.add(normalized_name)
        results.append(calculate_room(room, settings))

    room_results = tuple(results)
    gross_wall_area = sum(room.gross_wall_area_sq_ft for room in room_results)
    deductions = sum(room.opening_deductions_sq_ft for room in room_results)
    net_wall_area = sum(room.net_wall_area_sq_ft for room in room_results)
    ceiling_area = sum(room.ceiling_area_sq_ft for room in room_results)
    total_area = sum(room.total_paintable_area_sq_ft for room in room_results)
    primer_gallons = sum(room.primer_gallons for room in room_results)
    finish_gallons = sum(room.finish_gallons for room in room_results)
    buckets, singles = optimize_five_gallon_buckets(finish_gallons)
    primer_cost = primer_gallons * settings.primer_cost_per_gallon
    finish_cost = (
        buckets * (5 * settings.finish_paint_cost_per_gallon - settings.bucket_discount)
        + singles * settings.finish_paint_cost_per_gallon
    )
    material_cost = primer_cost + finish_cost
    labor_hours = sum(room.labor_hours for room in room_results)
    labor_cost = labor_hours * settings.labor_rate_per_hour

    return ProjectResult(
        settings=settings,
        rooms=room_results,
        gross_wall_area_sq_ft=gross_wall_area,
        opening_deductions_sq_ft=deductions,
        net_wall_area_sq_ft=net_wall_area,
        ceiling_area_sq_ft=ceiling_area,
        total_paintable_area_sq_ft=total_area,
        primer_gallons=primer_gallons,
        finish_gallons=finish_gallons,
        finish_buckets=buckets,
        finish_single_gallons=singles,
        primer_material_cost=primer_cost,
        finish_material_cost=finish_cost,
        total_material_cost=material_cost,
        labor_hours=labor_hours,
        labor_cost=labor_cost,
        bid_total=material_cost + labor_cost,
    )
