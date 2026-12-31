import math


def validate_point(point, view_name, index, point_name):
    if not isinstance(point, list) or len(point) != 2:
        raise ValueError(
            f"{view_name}: segment {index}: "
            f"{point_name} must contain two coordinates."
        )

    for coordinate in point:
        if (
            isinstance(coordinate, bool)
            or not isinstance(coordinate, (int, float))
            or not math.isfinite(coordinate)
        ):
            raise ValueError(
                f"{view_name}: segment {index}: "
                f"{point_name} coordinates must be finite numbers."
            )


def validate_segment(segment, view_name, index):
    if not isinstance(segment, dict):
        raise ValueError(f"{view_name}: segment {index} must be an object.")

    required = {"start", "end", "line_type"}

    if not required.issubset(segment):
        raise ValueError(f"{view_name}: segment {index} is incomplete.")

    validate_point(segment["start"], view_name, index, "start")
    validate_point(segment["end"], view_name, index, "end")

    if segment["start"] == segment["end"]:
        raise ValueError(f"{view_name}: segment {index} has zero length.")

    if segment["line_type"] not in ("visible", "hidden"):
        raise ValueError(
            f"{view_name}: segment {index}: line_type must be "
            f"'visible' or 'hidden'."
        )

    x1, y1 = segment["start"]
    x2, y2 = segment["end"]

    if x1 != x2 and y1 != y2:
        raise ValueError(
            f"{view_name}: segment {index} must be horizontal or vertical."
        )


def validate_view(view_data, view_name):
    if not isinstance(view_data, dict):
        raise ValueError(f"{view_name} must be an object.")

    segments = view_data.get("segments")

    if not isinstance(segments, list) or not segments:
        raise ValueError(f"{view_name} must contain segments.")

    for index, segment in enumerate(segments, start=1):
        validate_segment(segment, view_name, index)


def validate_input_data(data):
    if not isinstance(data, dict):
        raise ValueError("JSON root must be an object.")

    if not {"front_view", "top_view"}.issubset(data):
        raise ValueError("front_view and top_view are required.")

    validate_view(data["front_view"], "front_view")
    validate_view(data["top_view"], "top_view")

    return True

