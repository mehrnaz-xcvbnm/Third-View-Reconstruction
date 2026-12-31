
import matplotlib.pyplot as plt


MAX_DRAWN = 4


def draw_left_view(segments, ax, title):
    """
    پاره‌خط‌ها را روی یک محور می‌کشد.
    visible = خط پیوسته،  hidden = خط‌چین،  unknown = خط نازک خاکستری
    """
    all_u = []
    all_v = []

    for segment in segments:
        start_u, start_v = segment["start"]
        end_u, end_v = segment["end"]

        all_u.extend([start_u, end_u])
        all_v.extend([start_v, end_v])

        line_type = segment["line_type"]

        if line_type == "hidden":
            style, color, width = (0, (4, 3)), "black", 2
        elif line_type == "visible":
            style, color, width = "-", "black", 2
        else:
            style, color, width = "-", "gray", 1.5

        ax.plot(
            [start_u, end_u],
            [start_v, end_v],
            color=color,
            linewidth=width,
            linestyle=style
        )

    margin = 0.5

    ax.set_xlim(min(all_u) - margin, max(all_u) + margin)
    ax.set_ylim(min(all_v) - margin, max(all_v) + margin)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xlabel("Y axis (front of the object on the right)")
    ax.set_ylabel("Z axis")
    ax.set_title(title)
    ax.grid(True, linestyle="--", alpha=0.5)


def draw_results(result, save_path=None, show=True):
    """
    اگر جواب یکتا باشد، یک شکل می‌کشد؛ اگر چند جواب باشد (ابهام)، همه را؛
    اگر هیچ جوابی نباشد، نمای کاندید را با رنگ خاکستری نشان می‌دهد.
    """
    solutions = result["solutions"]

    if solutions:
        items = []
        count = len(solutions)

        for number, solution in enumerate(solutions[:MAX_DRAWN], start=1):
            title = "Reconstructed Left-Side View"

            if count > 1:
                title += f" (solution {number} of {count})"

            items.append((solution["left_view"], title))
    elif result["candidate_left_view"]:
        items = [(
            result["candidate_left_view"],
            "No consistent solid found (unchecked candidate lines)"
        )]
    else:
        print("No segments available to display.")
        return

    columns = min(len(items), 2)
    rows = (len(items) + columns - 1) // columns

    fig, axes = plt.subplots(
        rows, columns,
        figsize=(6 * columns, 5 * rows),
        squeeze=False
    )

    for index, ax in enumerate(axes.flat):
        if index < len(items):
            draw_left_view(items[index][0], ax, items[index][1])
        else:
            ax.set_axis_off()

    fig.tight_layout()

    if save_path:
        fig.savefig(save_path, dpi=130)

    if show:
        plt.show()

    plt.close(fig)