# Python File Automation Guide for FaEB

This guide explains the Python automation scripts for walking through files and batch testing the FaEB tool.

## Available Scripts

### 1. `simple_file_walker.py` - Basic Examples

A simple script demonstrating 5 different methods for walking through files in Python.

**Usage:**
```bash
python3 simple_file_walker.py
```

**Methods demonstrated:**
- `os.walk()` - Classic directory tree traversal
- `glob` - Pattern-based file matching
- `pathlib` - Modern Python 3.4+ approach
- Line-by-line file reading
- Filtering by file extensions

### 2. `automate_walkthrough.py` - Advanced File Walking

A comprehensive utility class for advanced file operations.

**Usage:**
```bash
python3 automate_walkthrough.py
```

**Features:**
- Recursive file searching with patterns
- File filtering by extension
- File information extraction (size, modified time, etc.)
- Directory tree walking
- Multiple file type searching

**API Example:**
```python
from automate_walkthrough import FileWalker

# Initialize walker
walker = FileWalker(".")

# Find all .cif files
for cif_file in walker.walk_by_extension(".cif"):
    print(cif_file)

# Get file information
info = walker.get_file_info(cif_file)
print(info['size'], info['modified'])

# Find multiple file types
results = walker.find_files_by_extensions([".cif", ".def"])
```

### 3. `batch_test_faeb.py` - Automated Batch Testing

Automates running FaEB with multiple structure and forcefield combinations.

**Prerequisites:**
```bash
make all  # Compile FaEB first
```

**Usage:**
```bash
python3 batch_test_faeb.py
```

**Features:**
- Automatic discovery of structure files (.cif)
- Automatic discovery of forcefield files (.def)
- Batch processing of all combinations
- Multiple temperature testing
- CSV output of results
- Error handling and timeout management
- Summary statistics

**Customization:**

Edit the `main()` function to modify test parameters:

```python
results = runner.batch_run(
    structures=structures,
    forcefields=forcefields,
    temperatures=[298, 323, 348],  # Add/modify temperatures
    adsorbates=["Xe", "Ar", "Kr"],  # Add more adsorbates
    output_file="my_results.csv"
)
```

**Output Format:**

Results are saved to a timestamped CSV file with columns:
- structure
- forcefield
- temperature
- adsorbate
- adsorption_enthalpy
- henry_coefficient
- basin_energy
- transition_state_energy
- barrier_energy (calculated)
- computation_time
- status

## Common Use Cases

### Use Case 1: Find all structure files

```python
from pathlib import Path

# Simple method
cif_files = list(Path(".").rglob("*.cif"))
for f in cif_files:
    print(f)
```

### Use Case 2: Process all forcefields with one structure

```python
from batch_test_faeb import FaEBBatchRunner

runner = FaEBBatchRunner()
structures = [Path("structure/KAXQIL_clean.cif")]
forcefields = runner.find_forcefields()

results = runner.batch_run(structures, forcefields)
```

### Use Case 3: Read and parse FaEB output

```python
import csv

with open('batch_results.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        if row['status'] == 'success':
            barrier = float(row['barrier_energy'])
            print(f"{row['structure']}: {barrier:.2f} kJ/mol")
```

### Use Case 4: Walk through directory and filter files

```python
import os

for root, dirs, files in os.walk("."):
    # Skip hidden directories
    dirs[:] = [d for d in dirs if not d.startswith('.')]

    for file in files:
        if file.endswith('.cif'):
            filepath = os.path.join(root, file)
            print(f"Found: {filepath}")
```

## Quick Reference

### Walking Methods Comparison

| Method | Pros | Cons | Use When |
|--------|------|------|----------|
| `os.walk()` | Standard library, flexible | More verbose | Need full control |
| `glob.glob()` | Simple pattern matching | Limited features | Simple searches |
| `pathlib.rglob()` | Modern, clean API | Requires Python 3.4+ | New projects |
| `FileWalker class` | Reusable, feature-rich | Custom code | Complex projects |

### File Reading Methods

```python
# Method 1: Read entire file
with open('file.txt', 'r') as f:
    content = f.read()

# Method 2: Read lines as list
with open('file.txt', 'r') as f:
    lines = f.readlines()

# Method 3: Iterate line by line (memory efficient)
with open('file.txt', 'r') as f:
    for line in f:
        process(line)

# Method 4: With line numbers
with open('file.txt', 'r') as f:
    for num, line in enumerate(f, 1):
        print(f"{num}: {line}")
```

## Integration Examples

### Example: Automated Testing Pipeline

```python
#!/usr/bin/env python3
from batch_test_faeb import FaEBBatchRunner
from pathlib import Path

# Setup
runner = FaEBBatchRunner()
structures = runner.find_structures()
forcefields = runner.find_forcefields()

# Run tests
results = runner.batch_run(
    structures=structures,
    forcefields=forcefields,
    temperatures=[298],
    adsorbates=["Xe"]
)

# Analyze results
successful = [r for r in results if r['status'] == 'success']
print(f"Success rate: {len(successful)}/{len(results)}")

# Find best performance
best = min(successful, key=lambda x: x['barrier_energy'])
print(f"Lowest barrier: {best['barrier_energy']:.2f} kJ/mol")
print(f"  Structure: {best['structure']}")
print(f"  Forcefield: {best['forcefield']}")
```

## Troubleshooting

### FaEB executable not found
```bash
make all  # Compile the project first
```

### Permission denied
```bash
chmod +x *.py  # Make scripts executable
```

### Module not found
```python
# Ensure you're in the correct directory
import os
print(os.getcwd())  # Should show /home/user/FaEB
```

### No files found
```python
# Check if directories exist
from pathlib import Path
print(list(Path("structure").glob("*.cif")))
print(list(Path("forcefield").glob("*.def")))
```

## Performance Tips

1. **Use generators** for large file sets to save memory:
   ```python
   # Good - uses generator
   for file in walker.walk_files("*.cif"):
       process(file)

   # Avoid - loads all into memory
   files = list(walker.walk_files("*.cif"))
   ```

2. **Filter early** to reduce processing:
   ```python
   # Good - filter during walk
   for file in walker.walk_by_extension(".cif"):
       ...

   # Avoid - filter after collecting all
   all_files = walker.walk_files()
   cif_files = [f for f in all_files if f.suffix == ".cif"]
   ```

3. **Use pathlib** for path operations:
   ```python
   # Good - pathlib handles OS differences
   path = Path("structure") / "file.cif"

   # Avoid - manual string concatenation
   path = "structure" + "/" + "file.cif"
   ```

## Further Reading

- Python `os` module: https://docs.python.org/3/library/os.html
- Python `pathlib` module: https://docs.python.org/3/library/pathlib.html
- Python `glob` module: https://docs.python.org/3/library/glob.html
- FaEB repository: https://github.com/coudertlab/FaEB
