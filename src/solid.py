
"""
مرحله «اعتبارسنجی و بازسازی جسم» (مراحل ۵ و ۶ پروپوزال).

ایده:
  1. همه مختصات‌های x و y و z را جمع می‌کنیم؛ فضا به سلول‌های کوچک (مثل بلوک‌های
     لگو) تقسیم می‌شود. یک «جسم» یعنی مجموعه‌ای از این سلول‌ها.
  2. سایه (ناحیه داخل خط بیرونی) هر نما را پیدا می‌کنیم.
  3. بزرگ‌ترین جسمی که با هر دو سایه جور است را می‌سازیم.
  4. همه جسم‌هایی را که خطوط visible و hidden هر دو نما را دقیقاً می‌سازند
     پیدا می‌کنیم. اگر بیش از یکی بود، یعنی «ابهام» داریم.
  5. نمای چپِ هر جسم را می‌کشیم و برای هر لبه تعیین می‌کنیم visible است یا hidden.

قرارداد (روش زاویه اول):
  x = چپ به راست،  y = عمق (y=0 سمت جلو)،  z = ارتفاع
  نمای روبه‌رو (x, z)   نمای بالا (x, y)   نمای چپ (y, z)
  در نمای چپ، جلوی جسم سمت راست کشیده می‌شود (SIDE_FRONT_ON_RIGHT).
"""

from collections import deque


ROUND = 6
SIDE_FRONT_ON_RIGHT = True
MAX_STATES = 20000

VISIBLE = "visible"
HIDDEN = "hidden"


# ---------------------------------------------------------------
# تبدیل داده‌های پروژه به «خط»: ((u1, v1), (u2, v2), نوع)
# ---------------------------------------------------------------
def segments_to_lines(segments):
    lines = []

    for segment in segments:
        start = (round(segment.start.u, ROUND), round(segment.start.v, ROUND))
        end = (round(segment.end.u, ROUND), round(segment.end.v, ROUND))
        lines.append((start, end, segment.line_type))

    return lines


def lines_to_dicts(lines):
    return [
        {"start": list(start), "end": list(end), "line_type": line_type}
        for start, end, line_type in sorted(lines)
    ]


# ---------------------------------------------------------------
# «پاره‌خط واحد»: هر خط به تکه‌های کوچک بین مختصات‌های شبکه شکسته می‌شود
#   کلید ("v", i, j) : تکه عمودی روی خط i (از u) بین v[j] و v[j+1]
#   کلید ("h", i, j) : تکه افقی روی خط j (از v) بین u[i] و u[i+1]
# اگر دو خط روی هم بیفتند، visible بر hidden اولویت دارد.
# ---------------------------------------------------------------
def put_unit(units, key, line_type):
    if key not in units or line_type == VISIBLE:
        units[key] = line_type


def lines_to_units(lines, us, vs):
    index_u = {u: i for i, u in enumerate(us)}
    index_v = {v: i for i, v in enumerate(vs)}
    units = {}

    for (u1, v1), (u2, v2), line_type in lines:
        if u1 == u2:
            i = index_u[u1]
            low, high = sorted((index_v[v1], index_v[v2]))

            for j in range(low, high):
                put_unit(units, ("v", i, j), line_type)
        else:
            j = index_v[v1]
            low, high = sorted((index_u[u1], index_u[u2]))

            for i in range(low, high):
                put_unit(units, ("h", i, j), line_type)

    return units


def units_to_lines(units, us, vs):
    """تکه‌های هم‌راستا و هم‌نوع را دوباره به خط‌های بلند تبدیل می‌کند."""
    lines = []

    for orientation in ("v", "h"):
        groups = {}

        for (kind, i, j), line_type in units.items():
            if kind != orientation:
                continue

            if orientation == "v":
                line_index, span = i, j
            else:
                line_index, span = j, i

            groups.setdefault((line_index, line_type), []).append(span)

        for (line_index, line_type), spans in groups.items():
            spans.sort()
            start = previous = spans[0]

            for span in spans[1:] + [None]:
                if span is not None and span == previous + 1:
                    previous = span
                    continue

                if orientation == "v":
                    a = (us[line_index], vs[start])
                    b = (us[line_index], vs[previous + 1])
                else:
                    a = (us[start], vs[line_index])
                    b = (us[previous + 1], vs[line_index])

                lines.append((a, b, line_type))

                if span is not None:
                    start = previous = span

    return lines


# ---------------------------------------------------------------
# شبکه
# ---------------------------------------------------------------
def build_grid(front_lines, top_lines):
    xs = sorted({p[0] for a, b, _ in front_lines + top_lines for p in (a, b)})
    zs = sorted({p[1] for a, b, _ in front_lines for p in (a, b)})
    ys = sorted({p[1] for a, b, _ in top_lines for p in (a, b)})

    return xs, ys, zs


def left_view_grid(xs, ys, zs):
    if SIDE_FRONT_ON_RIGHT:
        us = sorted(round(ys[0] + ys[-1] - y, ROUND) for y in ys)
    else:
        us = list(ys)

    return us, zs


# ---------------------------------------------------------------
# سایه هر نما: از بیرون «رنگ می‌ریزیم»؛ هرجا نرسید، داخل شکل است.
# فقط خط‌های visible مانع هستند.
# ---------------------------------------------------------------
def silhouette(lines, us, vs):
    units = lines_to_units(lines, us, vs)
    walls = {key for key, line_type in units.items() if line_type == VISIBLE}
    count_u, count_v = len(us) - 1, len(vs) - 1

    outside = {(-1, -1)}
    queue = deque([(-1, -1)])

    while queue:
        a, b = queue.popleft()

        moves = (
            (a + 1, b, ("v", a + 1, b)),
            (a - 1, b, ("v", a, b)),
            (a, b + 1, ("h", a, b + 1)),
            (a, b - 1, ("h", a, b)),
        )

        for next_a, next_b, wall in moves:
            if not (-1 <= next_a <= count_u and -1 <= next_b <= count_v):
                continue

            if wall in walls or (next_a, next_b) in outside:
                continue

            outside.add((next_a, next_b))
            queue.append((next_a, next_b))

    return {
        (a, b)
        for a in range(count_u)
        for b in range(count_v)
        if (a, b) not in outside
    }


# ---------------------------------------------------------------
# جسم = مجموعه‌ای از سلول‌های (i, j, k)
# ---------------------------------------------------------------
def maximal_solid(front_area, top_area, dims):
    count_x, count_y, count_z = dims

    return frozenset(
        (i, j, k)
        for i in range(count_x)
        for j in range(count_y)
        for k in range(count_z)
        if (i, k) in front_area and (i, j) in top_area
    )


def project_solid(cells):
    front_area = {(i, k) for i, j, k in cells}
    top_area = {(i, j) for i, j, k in cells}

    return front_area, top_area


# ---------------------------------------------------------------
# کشیدن نماها از روی جسم
#   d = محور نگاه،  toward = جهت ناظر،  h و v = محور افقی و عمودی نما
# ---------------------------------------------------------------
VIEWS = {
    "front": {"d": 1, "toward": -1, "h": 0, "v": 2},
    "top": {"d": 2, "toward": +1, "h": 0, "v": 1},
    "left": {"d": 0, "toward": -1, "h": 1, "v": 2},
}


def solid_edges(cells, dims):
    """
    لبه‌های واقعی جسم را پیدا می‌کند. دور هر لبه ۴ سلول هست:
      ۱ یا ۳ سلول پر  -> لبه (گوشه محدب یا مقعر)
      ۲ سلول پر کنار هم -> سطح صاف، لبه نیست
      ۲ سلول پر قطری -> دو بلوک فقط در یک لبه به هم چسبیده‌اند (رد می‌شود)
    """
    edges = []
    touching_only_at_edge = False

    for e in range(3):
        p, q = [axis for axis in range(3) if axis != e]

        for a in range(dims[e]):
            for bp in range(dims[p] + 1):
                for bq in range(dims[q] + 1):
                    filled = {}

                    for dp in (0, 1):
                        for dq in (0, 1):
                            cell = [0, 0, 0]
                            cell[e] = a
                            cell[p] = bp - 1 + dp
                            cell[q] = bq - 1 + dq
                            filled[(dp, dq)] = tuple(cell) in cells

                    count = sum(filled.values())
                    diagonal = (
                        (filled[(0, 0)] and filled[(1, 1)])
                        or (filled[(1, 0)] and filled[(0, 1)])
                    )

                    if count == 2 and diagonal:
                        touching_only_at_edge = True

                    if count in (1, 3) or (count == 2 and diagonal):
                        edges.append((e, a, bp, bq))

    return edges, touching_only_at_edge


def is_hidden(cells, dims, edge, d, toward):
    """اگر بین ناظر و لبه ماده باشد، لبه پنهان است."""
    e, a, bp, bq = edge
    p, q = [axis for axis in range(3) if axis != e]

    if d == p:
        line_d, w, line_w = bp, q, bq
    else:
        line_d, w, line_w = bq, p, bp

    if toward < 0:
        steps = range(line_d - 1, -1, -1)
    else:
        steps = range(line_d, dims[d])

    for step in steps:
        cell1, cell2 = [0, 0, 0], [0, 0, 0]
        cell1[e] = cell2[e] = a
        cell1[d] = cell2[d] = step
        cell1[w], cell2[w] = line_w - 1, line_w

        if tuple(cell1) in cells and tuple(cell2) in cells:
            return True

    return False


def render_views(cells, dims, edges=None):
    """سه نمای front / top / left را به صورت «پاره‌خط واحد» برمی‌گرداند."""
    if edges is None:
        edges, _ = solid_edges(cells, dims)

    result = {}

    for name, view in VIEWS.items():
        d, toward = view["d"], view["toward"]
        h, v = view["h"], view["v"]
        mirror = name == "left" and SIDE_FRONT_ON_RIGHT
        units = {}

        for edge in edges:
            e, a, bp, bq = edge

            if e == d:
                continue

            p, q = [axis for axis in range(3) if axis != e]
            line_index = {p: bp, q: bq}

            if is_hidden(cells, dims, edge, d, toward):
                line_type = HIDDEN
            else:
                line_type = VISIBLE

            if e == h:
                span = dims[1] - 1 - a if mirror else a
                key = ("h", span, line_index[v])
            else:
                position = line_index[h]

                if mirror:
                    position = dims[1] - position

                key = ("v", position, a)

            put_unit(units, key, line_type)

        result[name] = units

    return result


# ---------------------------------------------------------------
# جست‌وجوی همه جسم‌های سازگار
# ---------------------------------------------------------------
def find_solutions(front_area, top_area, dims, target_front, target_top):
    biggest = maximal_solid(front_area, top_area, dims)

    if not biggest:
        raise ValueError("The outlines of the two views do not overlap.")

    def matches(cells):
        edges, touching = solid_edges(cells, dims)

        if touching:
            return False

        views = render_views(cells, dims, edges)

        return views["front"] == target_front and views["top"] == target_top

    solutions = []
    seen = {biggest}
    queue = deque([biggest])
    truncated = False

    while queue:
        cells = queue.popleft()

        if matches(cells):
            solutions.append(cells)

        for cell in cells:
            smaller = cells - {cell}

            if smaller in seen:
                continue

            if project_solid(smaller) != (front_area, top_area):
                continue

            if len(seen) >= MAX_STATES:
                truncated = True
                break

            seen.add(smaller)
            queue.append(smaller)

    return biggest, solutions, truncated


# ---------------------------------------------------------------
# تابع اصلی این ماژول
# ---------------------------------------------------------------
def reconstruct_solids(front_segments, top_segments):
    """
    ورودی: پاره‌خط‌های اصلی دو نما (خروجی build_segments)
    خروجی: دیکشنری با کلیدهای
        solutions    : فهرست جسم‌های سازگار؛ هرکدام {"cells", "left_view"}
        truncated    : اگر جست‌وجو به سقف رسید True است
        diagnostics  : اگر هیچ جسمی جور نشد، خط‌های ناهماهنگ را نشان می‌دهد
    """
    front_lines = segments_to_lines(front_segments)
    top_lines = segments_to_lines(top_segments)

    xs, ys, zs = build_grid(front_lines, top_lines)
    dims = (len(xs) - 1, len(ys) - 1, len(zs) - 1)

    if min(dims) < 1:
        raise ValueError(
            "Each view needs at least two different values on every axis."
        )

    front_area = silhouette(front_lines, xs, zs)
    top_area = silhouette(top_lines, xs, ys)

    if not front_area or not top_area:
        raise ValueError(
            "Each view needs a closed outline made of visible lines."
        )

    target_front = lines_to_units(front_lines, xs, zs)
    target_top = lines_to_units(top_lines, xs, ys)

    biggest, solutions, truncated = find_solutions(
        front_area, top_area, dims, target_front, target_top
    )

    left_us, left_vs = left_view_grid(xs, ys, zs)
    result = {"solutions": [], "truncated": truncated, "diagnostics": []}

    for cells in solutions:
        left_units = render_views(cells, dims)["left"]
        left_lines = units_to_lines(left_units, left_us, left_vs)

        result["solutions"].append({
            "cells": cells,
            "left_view": lines_to_dicts(left_lines),
        })

    if not solutions:
        views = render_views(biggest, dims)
        names = (
            ("front", target_front, xs, zs),
            ("top", target_top, xs, ys),
        )

        for name, target, us, vs in names:
            missing = {k: t for k, t in target.items() if views[name].get(k) != t}
            extra = {k: t for k, t in views[name].items() if target.get(k) != t}

            result["diagnostics"].append({
                "view": name,
                "missing": lines_to_dicts(units_to_lines(missing, us, vs)),
                "extra": lines_to_dicts(units_to_lines(extra, us, vs)),
            })

    return result
