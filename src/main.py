import sys

import click
from dotenv import load_dotenv

load_dotenv()

from src.ocr import extract_attendance
from src.parser import parse
from src.report import calculate, export_csv, merge, print_report


@click.command()
@click.argument("images", nargs=-1, required=True, type=click.Path(exists=True))
@click.option("--csv", "csv_path", default=None, help="Export results to CSV file.")
def main(images: tuple[str, ...], csv_path: str | None) -> None:
    """Read attendance sheet image(s) and print per-student attendance rates."""
    combined: dict[str, dict] = {}

    for image_path in images:
        click.echo(f"Processing {image_path} ...", err=True)
        raw = extract_attendance(image_path)
        sheet = parse(raw)
        results = calculate(sheet)
        combined = merge(combined, results) if combined else results

    print_report(combined)

    if csv_path:
        export_csv(combined, csv_path)


if __name__ == "__main__":
    main()
