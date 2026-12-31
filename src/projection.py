from src.geometry import Point2D, TOLERANCE


def project_point_to_left_view(point):
    return Point2D(
        u=point.y,
        v=point.z
    )


def same_point(point1, point2):
    return (
        abs(point1.u - point2.u) <= TOLERANCE
        and abs(point1.v - point2.v) <= TOLERANCE
    )


def segment_already_exists(start, end, segments):
    for segment in segments:
        old_start = Point2D(*segment["start"])
        old_end = Point2D(*segment["end"])

        same_direction = (
            same_point(start, old_start)
            and same_point(end, old_end)
        )

        opposite_direction = (
            same_point(start, old_end)
            and same_point(end, old_start)
        )

        if same_direction or opposite_direction:
            return True

    return False


def project_edges_to_left_view(candidate_vertices, candidate_edges):
    projected = []

    for edge in candidate_edges:
        start_3d = candidate_vertices[edge["start"]]
        end_3d = candidate_vertices[edge["end"]]

        start_2d = project_point_to_left_view(start_3d)
        end_2d = project_point_to_left_view(end_3d)

        if same_point(start_2d, end_2d):
            continue

        if segment_already_exists(start_2d, end_2d, projected):
            continue

        projected.append({
            "start": [start_2d.u, start_2d.v],
            "end": [end_2d.u, end_2d.v],
            "line_type": "unknown"
        })

    return projected



def merge_collinear_segments(segments):
    """
    پاره‌خط‌های هم‌راستا که روی هم افتاده‌اند یا به هم رسیده‌اند را یکی می‌کند.
    مثال: [0,0]->[0,4] و [0,0]->[0,2] می‌شود فقط [0,0]->[0,4].
    """
    if not segments:
        return []

    horizontal = {}
    vertical = {}

    for segment in segments:
        u1, v1 = segment["start"]
        u2, v2 = segment["end"]

        if abs(v1 - v2) <= TOLERANCE:
            horizontal.setdefault(round(v1, 9), []).append(
                (min(u1, u2), max(u1, u2))
            )
        else:
            vertical.setdefault(round(u1, 9), []).append(
                (min(v1, v2), max(v1, v2))
            )

    def union(intervals):
        intervals.sort()
        merged = [list(intervals[0])]

        for low, high in intervals[1:]:
            if low <= merged[-1][1] + TOLERANCE:
                merged[-1][1] = max(merged[-1][1], high)
            else:
                merged.append([low, high])

        return merged

    result = []

    for v, intervals in horizontal.items():
        for low, high in union(intervals):
            result.append({
                "start": [low, v],
                "end": [high, v],
                "line_type": "unknown"
            })

    for u, intervals in vertical.items():
        for low, high in union(intervals):
            result.append({
                "start": [u, low],
                "end": [u, high],
                "line_type": "unknown"
            })

    return result