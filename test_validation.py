"""Standard-library validation suite for the estimator calculation engine."""

import math
import unittest
from dataclasses import replace

from estimator import (
    NEW_DRYWALL,
    REPAINT,
    ProjectSettings,
    RoomInput,
    calculate_project,
    calculate_room,
    optimize_five_gallon_buckets,
)


class RequiredValidationCases(unittest.TestCase):
    def setUp(self):
        self.settings = ProjectSettings()

    def test_1_standard_repaint_room(self):
        project = calculate_project(
            self.settings,
            [
                RoomInput(
                    "Standard",
                    10,
                    12,
                    8,
                    standard_doors=1,
                    standard_windows=2,
                )
            ],
        )
        room = project.rooms[0]
        self.assertEqual(room.gross_wall_area_sq_ft, 352)
        self.assertEqual(room.opening_deductions_sq_ft, 51)
        self.assertEqual(room.net_wall_area_sq_ft, 301)
        self.assertEqual(room.ceiling_area_sq_ft, 0)
        self.assertEqual(room.total_paintable_area_sq_ft, 301)
        self.assertEqual(room.primer_gallons, 0)
        self.assertEqual(room.finish_gallons, 2)
        self.assertAlmostEqual(room.labor_hours, 4.51, places=2)

    def test_2_ceiling_included(self):
        project = calculate_project(
            self.settings,
            [RoomInput("Ceiling", 12, 12, 8, include_ceiling=True)],
        )
        self.assertEqual(project.gross_wall_area_sq_ft, 384)
        self.assertEqual(project.net_wall_area_sq_ft, 384)
        self.assertEqual(project.ceiling_area_sq_ft, 144)
        self.assertEqual(project.total_paintable_area_sq_ft, 528)
        self.assertEqual(project.finish_gallons, 4)
        self.assertEqual(project.primer_gallons, 0)

    def test_3_new_drywall_bucket_optimization(self):
        project = calculate_project(
            self.settings,
            [
                RoomInput(
                    "Drywall",
                    20,
                    20,
                    8,
                    include_ceiling=True,
                    surface_condition=NEW_DRYWALL,
                )
            ],
        )
        self.assertEqual(project.total_paintable_area_sq_ft, 1040)
        self.assertEqual(project.primer_gallons, 4)
        self.assertEqual(project.finish_gallons, 7)
        self.assertEqual(project.finish_buckets, 1)
        self.assertEqual(project.finish_single_gallons, 2)
        self.assertEqual(project.finish_material_cost, 300)
        self.assertAlmostEqual(project.labor_hours, 21.80, places=2)

    def test_4_custom_rates_high_ceiling_and_multiple_coats(self):
        settings = ProjectSettings(
            primer_cost_per_gallon=32.50,
            finish_paint_cost_per_gallon=52.00,
            bucket_discount=20.00,
            labor_rate_per_hour=68.00,
            waste_percent=15.0,
        )
        project = calculate_project(
            settings,
            [
                RoomInput(
                    "Custom",
                    18,
                    14,
                    12,
                    include_ceiling=True,
                    surface_condition=NEW_DRYWALL,
                    finish_coats=3,
                    standard_doors=1,
                    standard_windows=2,
                    trim_linear_ft=60,
                    paint_trim=True,
                )
            ],
        )
        room = project.rooms[0]
        self.assertEqual(room.gross_wall_area_sq_ft, 768)
        self.assertEqual(room.opening_deductions_sq_ft, 51)
        self.assertEqual(room.net_wall_area_sq_ft, 717)
        self.assertEqual(room.ceiling_area_sq_ft, 252)
        self.assertEqual(room.total_paintable_area_sq_ft, 969)
        self.assertEqual(room.primer_gallons, 4)
        self.assertEqual(room.finish_gallons, 9)
        self.assertEqual((project.finish_buckets, project.finish_single_gallons), (1, 4))
        self.assertEqual(project.primer_material_cost, 130)
        self.assertEqual(project.finish_material_cost, 448)
        self.assertEqual(project.total_material_cost, 578)
        self.assertAlmostEqual(room.labor_hours, 28.34, places=2)
        self.assertAlmostEqual(project.labor_cost, 1927.12, places=2)
        self.assertAlmostEqual(project.bid_total, 2505.12, places=2)

    def test_5_exact_five_gallon_bucket_boundary(self):
        settings = replace(self.settings, waste_percent=0)
        project = calculate_project(
            settings,
            [
                RoomInput(
                    "Bucket boundary",
                    10,
                    10,
                    36.875,
                    include_ceiling=True,
                    finish_coats=1,
                )
            ],
        )
        self.assertEqual(project.finish_gallons, 5)
        self.assertEqual((project.finish_buckets, project.finish_single_gallons), (1, 0))
        self.assertEqual(project.finish_material_cost, 210)

    def test_6_opening_deductions_clamp_to_zero(self):
        room = calculate_project(
            self.settings,
            [
                RoomInput(
                    "Oversized deductions",
                    10,
                    10,
                    8,
                    standard_doors=100,
                )
            ],
        ).rooms[0]
        self.assertEqual(room.gross_wall_area_sq_ft, 320)
        self.assertEqual(room.net_wall_area_sq_ft, 0)
        self.assertEqual(room.total_paintable_area_sq_ft, 0)
        self.assertEqual(room.primer_gallons, 0)
        self.assertEqual(room.finish_gallons, 0)
        self.assertEqual(room.labor_hours, 0.5)
        self.assertTrue(room.opening_deductions_exceed_gross)

    def test_7_trim_labor(self):
        settings = replace(self.settings, waste_percent=0)
        room = calculate_project(
            settings,
            [
                RoomInput(
                    "Trim",
                    10,
                    10,
                    8,
                    finish_coats=1,
                    trim_linear_ft=100,
                    paint_trim=True,
                )
            ],
        ).rooms[0]
        self.assertEqual(room.total_paintable_area_sq_ft, 320)
        self.assertAlmostEqual(320 / 150, 2.13, places=2)
        self.assertAlmostEqual(100 / 40, 2.50, places=2)
        self.assertAlmostEqual(room.labor_hours, 5.13, places=2)

    def test_8_project_aggregates_room_finish_gallons(self):
        project = calculate_project(
            self.settings,
            [
                RoomInput("First", 10, 10, 8, finish_coats=1),
                RoomInput("Second", 10, 10, 8, finish_coats=1),
            ],
        )
        self.assertEqual([room.finish_gallons for room in project.rooms], [1, 1])
        self.assertEqual(project.finish_gallons, 2)
        self.assertEqual(project.finish_buckets, 0)
        self.assertEqual(project.finish_single_gallons, 2)


class DocumentedEdgeCases(unittest.TestCase):
    def setUp(self):
        self.settings = ProjectSettings()

    def test_zero_openings_are_valid(self):
        settings = replace(self.settings, waste_percent=0)
        room = calculate_project(
            settings,
            [RoomInput("No openings", 10, 12, 8, finish_coats=2)],
        ).rooms[0]
        self.assertEqual(room.gross_wall_area_sq_ft, 352)
        self.assertEqual(room.opening_deductions_sq_ft, 0)
        self.assertEqual(room.net_wall_area_sq_ft, 352)
        self.assertEqual(room.finish_gallons, 2)
        self.assertAlmostEqual(room.labor_hours, 5.19, places=2)
        self.assertFalse(room.opening_deductions_exceed_gross)

    def test_deductions_exceed_wall_area_without_invalidating_room(self):
        room = calculate_project(
            self.settings,
            [
                RoomInput(
                    "Excess openings",
                    10,
                    10,
                    8,
                    standard_doors=16,
                )
            ],
        ).rooms[0]
        self.assertEqual(room.gross_wall_area_sq_ft, 320)
        self.assertEqual(room.opening_deductions_sq_ft, 336)
        self.assertEqual(room.net_wall_area_sq_ft, 0)
        self.assertEqual(room.total_paintable_area_sq_ft, 0)
        self.assertEqual(room.primer_gallons, 0)
        self.assertEqual(room.finish_gallons, 0)
        self.assertEqual(room.labor_hours, 0.5)
        self.assertTrue(room.opening_deductions_exceed_gross)

    def test_zero_dimensions_raise_field_specific_errors(self):
        expected = {
            "length_ft": "Length (ft) must be greater than 0. Enter a positive number of feet.",
            "width_ft": "Width (ft) must be greater than 0. Enter a positive number of feet.",
            "ceiling_height_ft": (
                "Ceiling Height (ft) must be greater than 0. "
                "Enter a positive number of feet."
            ),
        }
        for field, message in expected.items():
            with self.subTest(field=field):
                room = replace(RoomInput("Invalid dimensions", 10, 10, 8), **{field: 0})
                with self.assertRaises(ValueError) as raised:
                    calculate_room(room, self.settings)
                self.assertEqual(str(raised.exception), message)


class CalculationProperties(unittest.TestCase):
    def test_geometry_deductions_clamp_ceiling_and_paint_rounding(self):
        settings = ProjectSettings(waste_percent=17.5)
        for length, width, height, doors, windows, include_ceiling, condition, coats in (
            (7.5, 11, 8.25, 0, 0, False, REPAINT, 1),
            (13, 9.5, 10, 2, 1, True, NEW_DRYWALL, 2),
            (4, 6, 7, 3, 5, True, REPAINT, 3),
            (16.25, 12, 9.5, 1, 4, False, NEW_DRYWALL, 1),
        ):
            with self.subTest(length=length, width=width):
                room_input = RoomInput(
                    "Property room",
                    length,
                    width,
                    height,
                    include_ceiling=include_ceiling,
                    surface_condition=condition,
                    finish_coats=coats,
                    standard_doors=doors,
                    standard_windows=windows,
                )
                room = calculate_room(room_input, settings)
                gross = 2 * (length + width) * height
                deductions = doors * 21 + windows * 15
                net = max(0, gross - deductions)
                ceiling = length * width if include_ceiling else 0
                total_area = net + ceiling
                self.assertAlmostEqual(room.gross_wall_area_sq_ft, gross)
                self.assertEqual(room.opening_deductions_sq_ft, deductions)
                self.assertAlmostEqual(room.net_wall_area_sq_ft, net)
                self.assertGreaterEqual(room.net_wall_area_sq_ft, 0)
                self.assertLessEqual(room.net_wall_area_sq_ft, room.gross_wall_area_sq_ft)
                self.assertAlmostEqual(room.ceiling_area_sq_ft, ceiling)
                self.assertAlmostEqual(room.total_paintable_area_sq_ft, total_area)

                multiplier = 1 + settings.waste_percent / 100
                expected_primer = (
                    math.ceil(total_area / 350 * multiplier)
                    if condition == NEW_DRYWALL
                    else 0
                )
                expected_finish = math.ceil(total_area * coats / 375 * multiplier)
                self.assertEqual(room.primer_gallons, expected_primer)
                self.assertEqual(room.finish_gallons, expected_finish)
                self.assertIsInstance(room.primer_gallons, int)
                self.assertIsInstance(room.finish_gallons, int)
                self.assertGreaterEqual(room.primer_gallons, 0)
                self.assertGreaterEqual(room.finish_gallons, 0)
                if room.primer_gallons:
                    self.assertGreater(room.primer_gallons, 0)
                if room.finish_gallons:
                    self.assertGreater(room.finish_gallons, 0)

    def test_bucket_optimization_and_material_cost_properties(self):
        settings = ProjectSettings()
        for gallons in range(0, 16):
            with self.subTest(gallons=gallons):
                buckets, singles = optimize_five_gallon_buckets(gallons)
                self.assertEqual(buckets * 5 + singles, gallons)
                self.assertGreaterEqual(singles, 0)
                self.assertLess(singles, 5)

        for length in (8, 10, 12, 14, 16):
            project = calculate_project(
                settings,
                [
                    RoomInput(
                        f"Room {length}",
                        length,
                        10,
                        8,
                        surface_condition=NEW_DRYWALL,
                        finish_coats=2,
                    )
                ],
            )
            expected_buckets, expected_singles = divmod(project.finish_gallons, 5)
            self.assertEqual(project.finish_buckets, expected_buckets)
            self.assertEqual(project.finish_single_gallons, expected_singles)
            self.assertEqual(
                project.primer_material_cost,
                project.primer_gallons * settings.primer_cost_per_gallon,
            )
            expected_finish_cost = (
                expected_buckets
                * (5 * settings.finish_paint_cost_per_gallon - settings.bucket_discount)
                + expected_singles * settings.finish_paint_cost_per_gallon
            )
            self.assertEqual(project.finish_material_cost, expected_finish_cost)
            self.assertEqual(
                project.total_material_cost,
                project.primer_material_cost + project.finish_material_cost,
            )

    def test_project_labor_and_bid_totals_are_aggregated_without_room_rounding(self):
        settings = ProjectSettings(labor_rate_per_hour=63.25)
        rooms = (
            RoomInput("A", 9.5, 11, 8, finish_coats=1),
            RoomInput(
                "B",
                13,
                10,
                9,
                surface_condition=NEW_DRYWALL,
                finish_coats=3,
                trim_linear_ft=45,
                paint_trim=True,
            ),
            RoomInput("C", 6, 8, 7.5, standard_doors=20),
        )
        project = calculate_project(settings, rooms)
        expected_hours = sum(room.labor_hours for room in project.rooms)
        self.assertAlmostEqual(project.labor_hours, expected_hours)
        self.assertAlmostEqual(project.labor_cost, expected_hours * settings.labor_rate_per_hour)
        self.assertAlmostEqual(
            project.bid_total,
            project.total_material_cost + project.labor_cost,
        )
        self.assertAlmostEqual(
            project.gross_wall_area_sq_ft,
            sum(room.gross_wall_area_sq_ft for room in project.rooms),
        )
        self.assertAlmostEqual(
            project.opening_deductions_sq_ft,
            sum(room.opening_deductions_sq_ft for room in project.rooms),
        )
        self.assertAlmostEqual(
            project.net_wall_area_sq_ft,
            sum(room.net_wall_area_sq_ft for room in project.rooms),
        )
        self.assertAlmostEqual(
            project.ceiling_area_sq_ft,
            sum(room.ceiling_area_sq_ft for room in project.rooms),
        )
        self.assertAlmostEqual(
            project.total_paintable_area_sq_ft,
            sum(room.total_paintable_area_sq_ft for room in project.rooms),
        )

    def test_room_order_and_inputs_remain_unchanged_when_project_is_recalculated(self):
        first = RoomInput("First", 10, 12, 8)
        second = RoomInput("Second", 14, 16, 9)
        original_rooms = (first, second)
        project = calculate_project(ProjectSettings(), original_rooms)
        self.assertEqual(tuple(result.room for result in project.rooms), original_rooms)

        edited_first = replace(first, length_ft=20)
        edited_project = calculate_project(ProjectSettings(), (edited_first, second))
        self.assertEqual(first.length_ft, 10)
        self.assertEqual(second.length_ft, 14)
        self.assertEqual(edited_project.rooms[1].room, second)
        self.assertEqual(tuple(result.room for result in project.rooms), original_rooms)


if __name__ == "__main__":
    unittest.main(verbosity=2)
