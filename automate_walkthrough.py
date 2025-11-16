#!/usr/bin/env python3
"""
File Walkthrough Automation Script for FaEB
Recursively walks through directories and processes files
"""

import os
import glob
import pathlib
from typing import List, Dict, Generator


class FileWalker:
    """Utility class for walking through files and directories"""

    def __init__(self, root_dir: str = "."):
        """
        Initialize FileWalker

        Args:
            root_dir: Root directory to start walking from
        """
        self.root_dir = pathlib.Path(root_dir).resolve()

    def walk_files(self, pattern: str = "*") -> Generator[pathlib.Path, None, None]:
        """
        Recursively walk through all files matching pattern

        Args:
            pattern: Glob pattern to match files (e.g., "*.cif", "*.def")

        Yields:
            pathlib.Path objects for each matching file
        """
        for file_path in self.root_dir.rglob(pattern):
            if file_path.is_file():
                yield file_path

    def walk_by_extension(self, extension: str) -> Generator[pathlib.Path, None, None]:
        """
        Walk through files with specific extension

        Args:
            extension: File extension (e.g., ".cif", ".def")

        Yields:
            pathlib.Path objects for each matching file
        """
        pattern = f"*{extension}" if not extension.startswith("*") else extension
        yield from self.walk_files(pattern)

    def walk_directory_tree(self) -> Generator[tuple, None, None]:
        """
        Walk directory tree using os.walk

        Yields:
            Tuples of (dirpath, dirnames, filenames)
        """
        for dirpath, dirnames, filenames in os.walk(self.root_dir):
            yield dirpath, dirnames, filenames

    def find_files_by_extensions(self, extensions: List[str]) -> Dict[str, List[pathlib.Path]]:
        """
        Find all files grouped by extension

        Args:
            extensions: List of extensions to search for

        Returns:
            Dictionary mapping extension to list of file paths
        """
        results = {ext: [] for ext in extensions}

        for ext in extensions:
            for file_path in self.walk_by_extension(ext):
                results[ext].append(file_path)

        return results

    def get_file_info(self, file_path: pathlib.Path) -> Dict[str, any]:
        """
        Get detailed information about a file

        Args:
            file_path: Path to the file

        Returns:
            Dictionary with file information
        """
        stat = file_path.stat()
        return {
            "path": str(file_path),
            "name": file_path.name,
            "extension": file_path.suffix,
            "size": stat.st_size,
            "modified": stat.st_mtime,
            "is_file": file_path.is_file(),
            "is_dir": file_path.is_dir(),
            "parent": str(file_path.parent)
        }


def process_line_by_line(file_path: str):
    """
    Read and process file line by line

    Args:
        file_path: Path to file to process
    """
    print(f"\nProcessing: {file_path}")
    with open(file_path, 'r') as f:
        for line_num, line in enumerate(f, 1):
            # Process each line
            print(f"Line {line_num}: {line.rstrip()}")


def batch_process_files(directory: str, extension: str):
    """
    Batch process all files with given extension

    Args:
        directory: Directory to search
        extension: File extension to filter
    """
    walker = FileWalker(directory)

    print(f"Searching for {extension} files in {directory}...")
    for file_path in walker.walk_by_extension(extension):
        print(f"Found: {file_path}")
        # Add your processing logic here


def main():
    """Main function demonstrating file walkthrough usage"""

    # Example 1: Walk through all .cif structure files
    print("=" * 60)
    print("Example 1: Finding all CIF structure files")
    print("=" * 60)
    walker = FileWalker(".")
    cif_files = list(walker.walk_by_extension(".cif"))
    print(f"Found {len(cif_files)} CIF files:")
    for cif in cif_files:
        info = walker.get_file_info(cif)
        print(f"  - {info['name']} ({info['size']} bytes)")

    # Example 2: Walk through all forcefield definition files
    print("\n" + "=" * 60)
    print("Example 2: Finding all forcefield definition files")
    print("=" * 60)
    def_files = list(walker.walk_by_extension(".def"))
    print(f"Found {len(def_files)} DEF files:")
    for def_file in def_files:
        print(f"  - {def_file}")

    # Example 3: Find multiple file types
    print("\n" + "=" * 60)
    print("Example 3: Finding multiple file types")
    print("=" * 60)
    file_groups = walker.find_files_by_extensions([".cif", ".def", ".sh"])
    for ext, files in file_groups.items():
        print(f"\n{ext} files ({len(files)}):")
        for f in files:
            print(f"  - {f}")

    # Example 4: Walk directory tree
    print("\n" + "=" * 60)
    print("Example 4: Walking directory tree")
    print("=" * 60)
    for dirpath, dirnames, filenames in walker.walk_directory_tree():
        if filenames:  # Only show directories with files
            print(f"\nDirectory: {dirpath}")
            for filename in filenames[:5]:  # Limit to first 5 files
                print(f"  - {filename}")
            if len(filenames) > 5:
                print(f"  ... and {len(filenames) - 5} more files")


if __name__ == "__main__":
    main()
