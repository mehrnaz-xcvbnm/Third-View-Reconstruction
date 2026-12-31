
import argparse
import json
import sys
from pathlib import Path

from src.pipeline import run_pipeline
from src.visualization import draw_results


def clean_path(text):
    # وقتی فایل را داخل ترمینال می‌کشیم، مسیر با گیومه می‌آید
    return text.strip().strip('"').strip("'")


def line_text(segment):
    return f"{segment['start']} -> {segment['end']} [{segment['line_type']}]"


def print_summary(result, verbose):
    print("\nFront vertices:", len(result["front_graph"]["vertices"]))
    print("Front edges:", len(result["front_graph"]["edges"]))
    print("Top vertices:", len(result["top_graph"]["vertices"]))
    print("Top edges:", len(result["top_graph"]["edges"]))

    vertices = result["candidate_vertices"]
    edges = result["candidate_edges"]

    print("\n3D candidate vertices:", len(vertices))
    print("3D candidate edges:", len(edges))

    if verbose:
        for index, point in enumerate(vertices):
            print(f"Vertex {index}: X={point.x}, Y={point.y}, Z={point.z}")

        for index, edge in enumerate(edges):
            print(f"Edge {index}: {edge['start']} -> {edge['end']}")

        print("\nAdjacency list:")

        for index, neighbors in enumerate(result["adjacency"]):
            print(f"Vertex {index}: {neighbors}")

    solutions = result["solutions"]

    if not solutions:
        print("\nRESULT: no solid is consistent with both views.")
        print("The two views contradict each other, or the shape is outside")
        print("the supported domain. Differences found:")

        for item in result["diagnostics"]:
            for segment in item["missing"][:5]:
                print(f"  {item['view']}: expected, but not produced: "
                      f"{line_text(segment)}")

            for segment in item["extra"][:5]:
                print(f"  {item['view']}: produced, but not in the input: "
                      f"{line_text(segment)}")

        return

    if len(solutions) == 1:
        print("\nRESULT: unique solution.")
    else:
        print(f"\nRESULT: AMBIGUOUS - {len(solutions)} different solids "
              f"match the two views.")

    if result["truncated"]:
        print("WARNING: the search was cut off; there may be more solutions.")

    for number, solution in enumerate(solutions, start=1):
        print(f"\nSolution {number}: left-side view "
              f"({len(solution['left_view'])} lines)")

        for segment in solution["left_view"]:
            print("  ", line_text(segment))


def main():
    parser = argparse.ArgumentParser(
        description="Reconstruct the left-side view from front and top views."
    )
    parser.add_argument("path", nargs="?", help="path of the JSON file")
    parser.add_argument("--verbose", action="store_true",
                        help="print every candidate vertex and edge")
    parser.add_argument("--no-show", action="store_true",
                        help="save the figure but do not open a window")
    arguments = parser.parse_args()

    print("Third View Reconstruction")

    project_directory = Path(__file__).resolve().parent
    default_path = project_directory / "data" / "examples" / "sample_input.json"

    if arguments.path:
        file_path = clean_path(arguments.path)
    else:
        file_path = clean_path(
            input("Enter JSON path (press Enter for default): ")
        )

    if not file_path:
        file_path = str(default_path)

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)

        result = run_pipeline(data)
        print("\nJSON loaded and validated successfully!")
        print_summary(result, arguments.verbose)

        output_directory = project_directory / "output"
        output_directory.mkdir(exist_ok=True)
        figure_path = output_directory / (Path(file_path).stem + "_left_view.png")

        draw_results(result, save_path=figure_path, show=not arguments.no_show)
        print("\nFigure saved:", figure_path)

    except FileNotFoundError:
        print(f"Error: File not found: {file_path}")
        return 1

    except json.JSONDecodeError as error:
        print(f"Error: Invalid JSON format! ({error})")
        return 1

    except ValueError as error:
        print(f"Input validation error: {error}")
        return 1

    except OSError as error:
        print(f"Error: cannot read or write a file: {error}")
        return 1

    return 0 if result["solutions"] else 2


if __name__ == "__main__":
    sys.exit(main())
