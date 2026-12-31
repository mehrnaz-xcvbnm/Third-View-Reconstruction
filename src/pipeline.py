from src.input_validator import validate_input_data
from src.geometry import (
    build_segments,
    split_segments_at_intersections,
    build_view_graph
)
from src.reconstruction import (
    build_candidate_vertices,
    build_candidate_edges,
    build_adjacency_list
)
from src.projection import (
    project_edges_to_left_view,
    merge_collinear_segments
)
from src.solid import reconstruct_solids


def run_pipeline(data):
    """
    همه مراحل را پشت سر هم اجرا می‌کند و نتیجه را در یک دیکشنری برمی‌گرداند.
    main.py فقط چاپ و رسم می‌کند؛ آزمون‌ها هم از همین تابع استفاده می‌کنند.

    مرحله ۱: اعتبارسنجی ورودی
    مرحله ۲: ساخت گراف هر نما
    مرحله ۳: رأس‌ها و یال‌های سه‌بعدی کاندید (بدون اعتبارسنجی)
    مرحله ۴: اعتبارسنجی، ساخت جسم، تشخیص ابهام و خطوط visible/hidden
    """
    validate_input_data(data)

    front_raw = build_segments(data["front_view"])
    top_raw = build_segments(data["top_view"])

    front_segments = split_segments_at_intersections(front_raw)
    top_segments = split_segments_at_intersections(top_raw)

    front_graph = build_view_graph(front_segments)
    top_graph = build_view_graph(top_segments)

    candidate_vertices = build_candidate_vertices(
        front_graph["vertices"],
        top_graph["vertices"]
    )

    candidate_edges = build_candidate_edges(
        candidate_vertices,
        front_segments,
        top_segments
    )

    adjacency = build_adjacency_list(candidate_vertices, candidate_edges)

    candidate_left_view = merge_collinear_segments(
        project_edges_to_left_view(candidate_vertices, candidate_edges)
    )

    solid_result = reconstruct_solids(front_raw, top_raw)

    return {
        "front_graph": front_graph,
        "top_graph": top_graph,
        "candidate_vertices": candidate_vertices,
        "candidate_edges": candidate_edges,
        "adjacency": adjacency,
        "candidate_left_view": candidate_left_view,
        "solutions": solid_result["solutions"],
        "truncated": solid_result["truncated"],
        "diagnostics": solid_result["diagnostics"],
    }
