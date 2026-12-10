
"""Command-line interface for Wavewright."""

import argparse
from pathlib import Path
from urllib.parse import urlparse

from .scanner import scan_dataset


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Wavewright audio dataset scanner"
    )

    parser.add_argument(
        "--source",
        required=True,
        choices=["local", "s3"],
        help="Input source: local or s3",
    )

    parser.add_argument(
        "--input",
        required=True,
        help="Local directory or S3 URI",
    )

    parser.add_argument(
        "--output",
        default="dataset_report",
        help="Output directory",
    )

    args = parser.parse_args()

    output_path = Path(args.output)
    output_path.mkdir(parents=True, exist_ok=True)

    # This branch handles local input
    if args.source == "local":
        input_path = Path(args.input)

        if not input_path.exists():
            parser.error(f"Input path does not exist: {input_path}")

        if not input_path.is_dir():
            parser.error(f"Input must be a directory: {input_path}")

        scan_dataset(input_path, output_path)

    # Works for both s3 and r2
    elif args.source == "s3":
        parsed = urlparse(args.input)

        if parsed.scheme != "s3" or not parsed.netloc:
            parser.error(
                "S3 input must follow this format: "
                "s3://bucket-name/prefix/"
            )

        print(f"S3 bucket: {parsed.netloc}")
        print(f"S3 prefix: {parsed.path.lstrip('/')}")

        print("S3 support is not implemented yet.")


if __name__ == "__main__":
    main()
