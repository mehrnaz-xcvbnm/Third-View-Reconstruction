
import json
import unittest
from pathlib import Path

from src.pipeline import run_pipeline
from src.projection import merge_collinear_segments
from src.input_validator import validate_input_data


EXAMPLES = Path(__file__).resolve().parent.parent / "data" / "examples"


def load_example(name):
    with open(EXAMPLES / f"{name}.json", encoding="utf-8") as file:
        return json.load(file)


def as_set(segments):
    return {
        (tuple(s["start"]), tuple(s["end"]), s["line_type"])
        for s in segments
    }


class TestMergeSegments(unittest.TestCase):

    def test_overlapping_vertical_segments_become_one(self):
        segments = [
            {"start": [0, 0], "end": [0, 4], "line_type": "unknown"},
            {"start": [0, 0], "end": [0, 2], "line_type": "unknown"},
        ]

        result = merge_collinear_segments(segments)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["start"], [0, 0])
        self.assertEqual(result[0]["end"], [0, 4])

    def test_touching_segments_are_joined(self):
        segments = [
            {"start": [0, 1], "end": [2, 1], "line_type": "unknown"},
            {"start": [2, 1], "end": [5, 1], "line_type": "unknown"},
        ]

        self.assertEqual(len(merge_collinear_segments(segments)), 1)

    def test_separate_segments_stay_separate(self):
        segments = [
            {"start": [0, 1], "end": [1, 1], "line_type": "unknown"},
            {"start": [3, 1], "end": [4, 1], "line_type": "unknown"},
        ]

        self.assertEqual(len(merge_collinear_segments(segments)), 2)

    def test_empty_list(self):
        self.assertEqual(merge_collinear_segments([]), [])


class TestPipeline(unittest.TestCase):

    def test_box_has_a_plain_rectangle_as_left_view(self):
        result = run_pipeline(load_example("sample_input"))

        self.assertEqual(len(result["solutions"]), 1)

        expected = {
            ((0, 0), (2, 0), "visible"),
            ((0, 0), (0, 3), "visible"),
            ((2, 0), (2, 3), "visible"),
            ((0, 3), (2, 3), "visible"),
        }

        self.assertEqual(
            as_set(result["solutions"][0]["left_view"]), expected
        )

    def test_l_shape_left_view_has_one_hidden_line(self):
        result = run_pipeline(load_example("l_shape"))

        self.assertEqual(len(result["solutions"]), 1)

        expected = {
            ((0, 0), (2, 0), "visible"),
            ((0, 0), (0, 4), "visible"),
            ((2, 0), (2, 4), "visible"),
            ((0, 4), (2, 4), "visible"),
            ((0, 2), (2, 2), "hidden"),
        }

        self.assertEqual(
            as_set(result["solutions"][0]["left_view"]), expected
        )

    def test_candidate_view_has_no_overlapping_lines(self):
        result = run_pipeline(load_example("l_shape"))

        self.assertEqual(len(result["candidate_left_view"]), 5)

    def test_stepped_shape_has_two_hidden_lines(self):
        result = run_pipeline(load_example("stepped_shape"))

        self.assertEqual(len(result["solutions"]), 1)

        hidden = [
            s for s in result["solutions"][0]["left_view"]
            if s["line_type"] == "hidden"
        ]

        self.assertEqual(len(hidden), 2)

    def test_notch_has_hidden_lines_in_input_and_output(self):
        result = run_pipeline(load_example("notch_shape"))

        self.assertEqual(len(result["solutions"]), 1)

        hidden = [
            s for s in result["solutions"][0]["left_view"]
            if s["line_type"] == "hidden"
        ]

        self.assertEqual(len(hidden), 2)

    def test_ambiguous_input_gives_several_solutions(self):
        result = run_pipeline(load_example("ambiguous_shape"))

        self.assertGreater(len(result["solutions"]), 1)

    def test_inconsistent_views_give_no_solution_and_a_diagnosis(self):
        result = run_pipeline(load_example("inconsistent_example"))

        self.assertEqual(len(result["solutions"]), 0)
        self.assertTrue(
            any(item["extra"] for item in result["diagnostics"])
        )


class TestValidator(unittest.TestCase):

    def test_diagonal_segment_is_rejected(self):
        data = load_example("sample_input")
        data["front_view"]["segments"].append(
            {"start": [0, 0], "end": [1, 1], "line_type": "visible"}
        )

        with self.assertRaises(ValueError):
            validate_input_data(data)

    def test_unknown_line_type_is_rejected(self):
        data = load_example("sample_input")
        data["top_view"]["segments"][0]["line_type"] = "dotted"

        with self.assertRaises(ValueError):
            validate_input_data(data)

    def test_missing_view_is_rejected(self):
        data = load_example("sample_input")
        del data["top_view"]

        with self.assertRaises(ValueError):
            validate_input_data(data)


if __name__ == "__main__":
    unittest.main()
