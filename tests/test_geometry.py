
import unittest

from src.geometry import (
    Point2D,
    Point3D,
    Segment2D,
    points_equal,
    point_on_segment,
    find_intersection
)

from src.reconstruction import is_axis_aligned

from src.projection import (
    project_point_to_left_view,
    project_edges_to_left_view
)


class TestGeometry(unittest.TestCase):

    def test_points_equal(self):
        self.assertTrue(
            points_equal(
                Point2D(1, 2),
                Point2D(1, 2)
            )
        )

    def test_point_on_segment(self):
        segment = Segment2D(
            Point2D(0, 0),
            Point2D(4, 0),
            "visible"
        )

        self.assertTrue(
            point_on_segment(Point2D(2, 0), segment)
        )

    def test_find_intersection(self):
        horizontal = Segment2D(
            Point2D(0, 2),
            Point2D(4, 2),
            "visible"
        )

        vertical = Segment2D(
            Point2D(2, 0),
            Point2D(2, 4),
            "visible"
        )

        result = find_intersection(horizontal, vertical)

        self.assertIsNotNone(result)
        self.assertTrue(points_equal(result, Point2D(2, 2)))

    def test_axis_aligned_edge(self):
        self.assertTrue(
            is_axis_aligned(
                Point3D(0, 0, 0),
                Point3D(4, 0, 0)
            )
        )

    def test_diagonal_edge(self):
        self.assertFalse(
            is_axis_aligned(
                Point3D(0, 0, 0),
                Point3D(4, 2, 3)
            )
        )

    def test_left_projection(self):
        result = project_point_to_left_view(
            Point3D(1, 2, 3)
        )

        self.assertEqual(result.u, 2)
        self.assertEqual(result.v, 3)

    def test_duplicate_projection(self):
        vertices = [
            Point3D(0, 0, 0),
            Point3D(4, 0, 0),
            Point3D(0, 2, 0),
            Point3D(4, 2, 0)
        ]

        edges = [
            {"start": 0, "end": 2},
            {"start": 1, "end": 3}
        ]

        result = project_edges_to_left_view(vertices, edges)

        self.assertEqual(len(result), 1)


if __name__ == "__main__":
    unittest.main()

