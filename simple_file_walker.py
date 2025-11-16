#!/usr/bin/env python3
"""
Simple examples of walking through files in Python
"""

import os
import glob
from pathlib import Path


# Method 1: Using os.walk() - Classic approach
def walk_with_os():
    """Walk directory tree using os.walk()"""
    print("Method 1: Using os.walk()")
    print("-" * 40)

    for root, dirs, files in os.walk("."):
        # Skip hidden directories
        dirs[:] = [d for d in dirs if not d.startswith('.')]

        level = root.replace(".", "", 1).count(os.sep)
        indent = " " * 2 * level
        print(f"{indent}{os.path.basename(root)}/")

        sub_indent = " " * 2 * (level + 1)
        for file in files[:3]:  # Show first 3 files
            print(f"{sub_indent}{file}")
        if len(files) > 3:
            print(f"{sub_indent}... and {len(files) - 3} more")


# Method 2: Using glob - Pattern matching
def walk_with_glob():
    """Find files using glob patterns"""
    print("\nMethod 2: Using glob patterns")
    print("-" * 40)

    # Find all .cif files
    cif_files = glob.glob("**/*.cif", recursive=True)
    print(f"CIF files: {cif_files}")

    # Find all .def files
    def_files = glob.glob("**/*.def", recursive=True)
    print(f"DEF files: {def_files}")


# Method 3: Using pathlib - Modern approach
def walk_with_pathlib():
    """Walk directory using pathlib (Python 3.4+)"""
    print("\nMethod 3: Using pathlib (modern approach)")
    print("-" * 40)

    current_dir = Path(".")

    # Find all CIF files
    print("\nCIF structure files:")
    for cif_file in current_dir.rglob("*.cif"):
        print(f"  {cif_file}")
        # Get file size
        print(f"    Size: {cif_file.stat().st_size} bytes")

    # Find all DEF files
    print("\nForcefield definition files:")
    for def_file in current_dir.rglob("*.def"):
        print(f"  {def_file}")


# Method 4: Read file line by line
def read_file_lines(filepath):
    """Read and process file line by line"""
    print(f"\nMethod 4: Reading file line by line")
    print("-" * 40)
    print(f"Reading: {filepath}\n")

    try:
        with open(filepath, 'r') as f:
            for line_num, line in enumerate(f, 1):
                print(f"{line_num:4d}: {line.rstrip()}")
                if line_num >= 10:  # Only show first 10 lines
                    print("     ... (truncated)")
                    break
    except FileNotFoundError:
        print(f"File not found: {filepath}")
    except Exception as e:
        print(f"Error reading file: {e}")


# Method 5: Filter and process files
def filter_and_process():
    """Filter files by extension and process them"""
    print("\nMethod 5: Filter and process files")
    print("-" * 40)

    extensions = ['.cif', '.def', '.sh']
    file_counts = {}

    for ext in extensions:
        files = list(Path(".").rglob(f"*{ext}"))
        file_counts[ext] = len(files)
        print(f"{ext}: {len(files)} files")

        for f in files:
            print(f"  - {f.name} in {f.parent}")


def main():
    """Run all examples"""
    print("=" * 60)
    print("Python File Walking Examples")
    print("=" * 60)

    walk_with_os()
    walk_with_glob()
    walk_with_pathlib()

    # Read a sample file if it exists
    sample_file = "README.md"
    if os.path.exists(sample_file):
        read_file_lines(sample_file)

    filter_and_process()

    print("\n" + "=" * 60)
    print("Examples complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
