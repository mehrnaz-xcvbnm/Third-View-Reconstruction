
import math
from dataclasses import dataclass


TOLERANCE = 1e-9


@dataclass
class Point2D:
    u: float
    v: float


@dataclass
class Point3D:
    x: float
    y: float
    z: float


@dataclass
class Segment2D:
    start: Point2D
    end: Point2D
    line_type: str

    def length(self):
        return math.hypot(
            self.end.u - self.start.u,
            self.end.v - self.start.v
        )

    def is_horizontal(self):
        return math.isclose(
            self.start.v, self.end.v, abs_tol=TOLERANCE
        )

    def is_vertical(self):
        return math.isclose(
            self.start.u, self.end.u, abs_tol=TOLERANCE
        )


def points_equal(point1, point2):
    return (
        math.isclose(point1.u, point2.u, abs_tol=TOLERANCE)
        and math.isclose(point1.v, point2.v, abs_tol=TOLERANCE)
    )


def point_on_segment(point, segment):
    start = segment.start
    end = segment.end

    cross = (
        (point.u - start.u) * (end.v - start.v)
        - (point.v - start.v) * (end.u - start.u)
    )

    if not math.isclose(cross, 0, abs_tol=TOLERANCE):
        return False

    return (
        min(start.u, end.u) - TOLERANCE
        <= point.u <= max(start.u, end.u) + TOLERANCE
        and
        min(start.v, end.v) - TOLERANCE
        <= point.v <= max(start.v, end.v) + TOLERANCE
    )


def find_intersection(segment1, segment2):
    if segment1.is_horizontal() and segment2.is_vertical():
        point = Point2D(segment2.start.u, segment1.start.v)

    elif segment1.is_vertical() and segment2.is_horizontal():
        point = Point2D(segment1.start.u, segment2.start.v)

    else:
        return None

    if (
        point_on_segment(point, segment1)
        and point_on_segment(point, segment2)
    ):
        return point

    return None


def split_segments_at_intersections(segments):
    result = []

    for index, segment in enumerate(segments):
        points = [segment.start, segment.end]

        for other_index, other in enumerate(segments):
            if index == other_index:
                continue

            candidates = [other.start, other.end]
            intersection = find_intersection(segment, other)

            if intersection is not None:
                candidates.append(intersection)

            for candidate in candidates:
                if point_on_segment(candidate, segment):
                    if not any(points_equal(candidate, p) for p in points):
                        points.append(candidate)

        if segment.is_horizontal():
            points.sort(
                key=lambda p: p.u,
                reverse=segment.end.u < segment.start.u
            )
        else:
            points.sort(
                key=lambda p: p.v,
                reverse=segment.end.v < segment.start.v
            )

        for i in range(len(points) - 1):
            new_segment = Segment2D(
                points[i],
                points[i + 1],
                segment.line_type
            )

            if new_segment.length() > TOLERANCE:
                result.append(new_segment)

    return result


def find_point_index(points, target):
    for index, point in enumerate(points):
        if points_equal(point, target):
            return index
    return None


def build_view_graph(segments):
    vertices = []
    edges = []

    for segment in segments:
        start_index = find_point_index(vertices, segment.start)

        if start_index is None:
            vertices.append(segment.start)
            start_index = len(vertices) - 1

        end_index = find_point_index(vertices, segment.end)

        if end_index is None:
            vertices.append(segment.end)
            end_index = len(vertices) - 1

        edges.append({
            "start": start_index,
            "end": end_index,
            "line_type": segment.line_type
        })

    return {"vertices": vertices, "edges": edges}


def build_segments(view_data):
    segments = []

    for item in view_data["segments"]:
        segments.append(
            Segment2D(
                Point2D(*item["start"]),
                Point2D(*item["end"]),
                item["line_type"]
            )
        )

    return segments
