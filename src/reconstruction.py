import math

from src.geometry import (
    Point2D,
    Point3D,
    TOLERANCE,
    points_equal
)


def build_candidate_vertices(front_vertices, top_vertices):
    candidates = []

    for front in front_vertices:
        for top in top_vertices:

            if math.isclose(front.u, top.u, abs_tol=TOLERANCE):
                candidate = Point3D(
                    x=(front.u + top.u) / 2,
                    y=top.v,
                    z=front.v
                )

                duplicate = any(
                    math.isclose(candidate.x, p.x, abs_tol=TOLERANCE)
                    and math.isclose(candidate.y, p.y, abs_tol=TOLERANCE)
                    and math.isclose(candidate.z, p.z, abs_tol=TOLERANCE)
                    for p in candidates
                )

                if not duplicate:
                    candidates.append(candidate)

    return candidates


def segment_chain_covers(point1, point2, segments):
    if points_equal(point1, point2):
        return True

    intervals = []

    if math.isclose(point1.u, point2.u, abs_tol=TOLERANCE):
        fixed = point1.u
        target_start = min(point1.v, point2.v)
        target_end = max(point1.v, point2.v)
        vertical = True

    elif math.isclose(point1.v, point2.v, abs_tol=TOLERANCE):
        fixed = point1.v
        target_start = min(point1.u, point2.u)
        target_end = max(point1.u, point2.u)
        vertical = False

    else:
        return False

    for segment in segments:
        if vertical:
            if not segment.is_vertical():
                continue
            if not math.isclose(segment.start.u, fixed, abs_tol=TOLERANCE):
                continue

            start = min(segment.start.v, segment.end.v)
            end = max(segment.start.v, segment.end.v)

        else:
            if not segment.is_horizontal():
                continue
            if not math.isclose(segment.start.v, fixed, abs_tol=TOLERANCE):
                continue

            start = min(segment.start.u, segment.end.u)
            end = max(segment.start.u, segment.end.u)

        if (
            end >= target_start - TOLERANCE
            and start <= target_end + TOLERANCE
        ):
            intervals.append((
                max(start, target_start),
                min(end, target_end)
            ))

    intervals.sort(key=lambda item: item[0])

    covered_until = target_start

    for start, end in intervals:
        if start > covered_until + TOLERANCE:
            return False

        covered_until = max(covered_until, end)

        if covered_until >= target_end - TOLERANCE:
            return True

    return False


def projection_is_compatible(point1, point2, segments):
    if points_equal(point1, point2):
        return True

    return segment_chain_covers(point1, point2, segments)


def is_axis_aligned(point1, point2):
    same_x = math.isclose(point1.x, point2.x, abs_tol=TOLERANCE)
    same_y = math.isclose(point1.y, point2.y, abs_tol=TOLERANCE)
    same_z = math.isclose(point1.z, point2.z, abs_tol=TOLERANCE)

    changed_coordinates = (
        int(not same_x)
        + int(not same_y)
        + int(not same_z)
    )

    return changed_coordinates == 1


def build_candidate_edges(
    candidate_vertices,
    front_segments,
    top_segments
):
    edges = []

    for first in range(len(candidate_vertices)):
        for second in range(first + 1, len(candidate_vertices)):

            point1 = candidate_vertices[first]
            point2 = candidate_vertices[second]

            if not is_axis_aligned(point1, point2):
                continue

            front1 = Point2D(point1.x, point1.z)
            front2 = Point2D(point2.x, point2.z)

            top1 = Point2D(point1.x, point1.y)
            top2 = Point2D(point2.x, point2.y)

            front_match = projection_is_compatible(
                front1, front2, front_segments
            )

            top_match = projection_is_compatible(
                top1, top2, top_segments
            )

            if front_match and top_match:
                edges.append({
                    "start": first,
                    "end": second
                })

    return edges


def build_adjacency_list(candidate_vertices, candidate_edges):
    adjacency = [[] for _ in candidate_vertices]

    for edge in candidate_edges:
        start = edge["start"]
        end = edge["end"]

        adjacency[start].append(end)
        adjacency[end].append(start)

    return adjacency


