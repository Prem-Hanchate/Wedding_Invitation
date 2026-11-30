import argparse
import json
import os
import sys
import tempfile
import time
import zipfile
from pathlib import Path

import openpyxl


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
WORKBOOK = DATA_DIR / "Best wedding wishes form all.xlsx"
JSON_FILE = DATA_DIR / "wishes.json"


def workbook_signature():
    stat = WORKBOOK.stat()
    return stat.st_mtime_ns, stat.st_size


def convert_workbook():
    if not WORKBOOK.exists():
        if not JSON_FILE.exists():
            raise FileNotFoundError(
                f"Neither the source workbook nor {JSON_FILE.name} exists."
            )
        print(
            f"{WORKBOOK.name} is not present; keeping the committed "
            f"{JSON_FILE.name} unchanged."
        )
        return

    workbook = openpyxl.load_workbook(WORKBOOK, read_only=True, data_only=True)
    try:
        sheet = workbook.active
        sheet.reset_dimensions()
        header_rows = sheet.iter_rows(
            min_row=1,
            max_row=1,
            min_col=1,
            max_col=32,
            values_only=True,
        )
        headers = next(header_rows, None)
        if not headers:
            raise ValueError("The Excel workbook has no header row.")

        normalized_headers = [
            str(value).strip().casefold() if value is not None else ""
            for value in headers
        ]
        try:
            name_column = normalized_headers.index("name")
            message_column = normalized_headers.index("message")
        except ValueError as error:
            raise ValueError("The active sheet must contain Name and Message columns.") from error

        wishes = []
        skipped_rows = 0
        rows = sheet.iter_rows(
            min_row=2,
            min_col=1,
            max_col=len(headers),
            values_only=True,
        )
        for row in rows:
            name_value = row[name_column] if name_column < len(row) else None
            message_value = row[message_column] if message_column < len(row) else None
            name = str(name_value).strip() if name_value is not None else ""
            message = str(message_value).strip() if message_value is not None else ""

            if not name and not message:
                continue
            if not name or not message:
                skipped_rows += 1
                continue

            wishes.append({
                "id": str(len(wishes) + 1),
                "name": name,
                "message": message,
            })
    finally:
        workbook.close()

    content = json.dumps(wishes, ensure_ascii=False, indent=2) + "\n"
    current_content = JSON_FILE.read_text(encoding="utf-8") if JSON_FILE.exists() else None
    if current_content != content:
        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                newline="\n",
                dir=DATA_DIR,
                prefix=".wishes-",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_file.write(content)
                temporary_path = Path(temporary_file.name)
            os.replace(temporary_path, JSON_FILE)
        finally:
            if temporary_path and temporary_path.exists():
                temporary_path.unlink()
        print(f"Updated {JSON_FILE.name}: {len(wishes)} wishes in Excel row order.")
    else:
        print(f"{JSON_FILE.name} is already up to date ({len(wishes)} wishes).")

    if skipped_rows:
        print(
            f"Skipped {skipped_rows} row(s) missing a name or message.",
            file=sys.stderr,
        )


def watch_workbook():
    if not WORKBOOK.exists():
        raise FileNotFoundError(
            f"Cannot watch for workbook changes because {WORKBOOK.name} is not present."
        )
    last_signature = None
    print(f"Watching {WORKBOOK} for saved changes. Press Ctrl+C to stop.")
    while True:
        try:
            signature = workbook_signature()
            if signature != last_signature:
                time.sleep(1)
                if workbook_signature() != signature:
                    continue
                convert_workbook()
                last_signature = signature
            time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopped watching the workbook.")
            return
        except (
            OSError,
            ValueError,
            zipfile.BadZipFile,
            openpyxl.utils.exceptions.InvalidFileException,
        ) as error:
            print(f"Could not sync guest wishes: {error}", file=sys.stderr)
            time.sleep(2)


def main():
    parser = argparse.ArgumentParser(
        description="Convert the wedding wishes workbook to ordered JSON."
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="keep checking for saved workbook changes and refresh the JSON",
    )
    args = parser.parse_args()

    if args.watch:
        watch_workbook()
    else:
        convert_workbook()


if __name__ == "__main__":
    main()
