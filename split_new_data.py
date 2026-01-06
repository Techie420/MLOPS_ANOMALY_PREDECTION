"""
Line-based splitter for very large NEW_DATA.csv (3.7GB+).

We avoid pandas parsing entirely here to:
- Handle malformed CSV lines (bad quotes) without crashing
- Avoid loading the whole file into memory

Strategy:
- First pass: count total data lines (excluding header)
- Second pass: copy header to both outputs, then
  write first ~60% of data lines to train, remaining ~40% to test.

Note: This does NOT shuffle rows (to keep memory low). For anomaly
      detection on a big log-style table, that's usually fine.
"""

import sys
from pathlib import Path

INPUT_PATH = Path("logs/NEW_DATA.csv")
TRAIN_PATH = Path("logs/new_data_train.csv")
TEST_PATH = Path("logs/new_data_test.csv")


def count_data_lines(path: Path) -> int:
    """Count number of data lines (excluding header)."""
    total = 0
    with path.open("r", encoding="utf-8", errors="replace") as f:
        # Skip header
        header = next(f, None)
        for _ in f:
            total += 1
    return total


def split_file(path: Path, train_path: Path, test_path: Path, train_ratio: float = 0.6) -> None:
    """Split CSV into train/test by line count, without parsing."""
    if not path.exists():
        print(f"ERROR: {path} does not exist")
        sys.exit(1)

    print(f"Counting lines in {path} (this may take a while)...")
    sys.stdout.flush()
    total_data_lines = count_data_lines(path)
    if total_data_lines == 0:
        print("ERROR: No data lines found in NEW_DATA.csv")
        sys.exit(1)

    train_limit = int(total_data_lines * train_ratio)
    print(f"Total data lines: {total_data_lines}")
    print(f"Train lines (approx {int(train_ratio*100)}%): {train_limit}")
    print(f"Test  lines (approx {int((1-train_ratio)*100)}%): {total_data_lines - train_limit}")
    sys.stdout.flush()

    print("Splitting into train/test files...")
    sys.stdout.flush()

    with path.open("r", encoding="utf-8", errors="replace") as src, \
            train_path.open("w", encoding="utf-8", errors="replace") as train_f, \
            test_path.open("w", encoding="utf-8", errors="replace") as test_f:

        # Copy header to both
        header = next(src, "")
        train_f.write(header)
        test_f.write(header)

        # Write data lines
        for i, line in enumerate(src, start=1):
            if i <= train_limit:
                train_f.write(line)
            else:
                test_f.write(line)

            if i % 500000 == 0:
                print(f"  Processed {i}/{total_data_lines} lines...")
                sys.stdout.flush()

    print("\n" + "=" * 50)
    print("Split complete!")
    print("=" * 50)
    print(f"Train file: {train_path}")
    print(f"Test file : {test_path}")
    print("=" * 50)


if __name__ == "__main__":
    split_file(INPUT_PATH, TRAIN_PATH, TEST_PATH, train_ratio=0.6)
