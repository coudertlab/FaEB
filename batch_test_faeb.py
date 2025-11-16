#!/usr/bin/env python3
"""
Batch Testing Automation for FaEB
Automates running FaEB with multiple structure and forcefield combinations
"""

import os
import subprocess
import pathlib
import csv
import time
from datetime import datetime
from typing import List, Dict, Optional
import itertools


class FaEBBatchRunner:
    """Automates batch processing for FaEB energy barrier calculations"""

    def __init__(self, executable: str = "./faeb"):
        """
        Initialize batch runner

        Args:
            executable: Path to FaEB executable
        """
        self.executable = pathlib.Path(executable)
        if not self.executable.exists():
            print(f"Warning: {executable} not found. Run 'make all' first.")

    def find_structures(self, directory: str = "structure") -> List[pathlib.Path]:
        """
        Find all structure files (.cif)

        Args:
            directory: Directory containing structure files

        Returns:
            List of structure file paths
        """
        structure_dir = pathlib.Path(directory)
        if not structure_dir.exists():
            return []
        return sorted(structure_dir.glob("*.cif"))

    def find_forcefields(self, directory: str = "forcefield") -> List[pathlib.Path]:
        """
        Find all forcefield definition files (.def)

        Args:
            directory: Directory containing forcefield files

        Returns:
            List of forcefield file paths
        """
        ff_dir = pathlib.Path(directory)
        if not ff_dir.exists():
            return []
        return sorted(ff_dir.glob("*.def"))

    def run_faeb(self, structure: str, forcefield: str, temperature: float = 298,
                 grid_size: int = 12, adsorbate: str = "Xe",
                 sigma: float = 0.12) -> Optional[Dict]:
        """
        Run FaEB with specified parameters

        Args:
            structure: Path to structure file
            forcefield: Path to forcefield file
            temperature: Temperature in K
            grid_size: Grid size parameter
            adsorbate: Adsorbate type
            sigma: Sigma parameter

        Returns:
            Dictionary with results or None if failed
        """
        cmd = [
            str(self.executable),
            str(structure),
            str(forcefield),
            str(temperature),
            str(grid_size),
            str(adsorbate),
            str(sigma)
        ]

        try:
            print(f"Running: {' '.join(cmd)}")
            start_time = time.time()
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            elapsed_time = time.time() - start_time

            if result.returncode == 0 and result.stdout:
                # Parse CSV output
                lines = result.stdout.strip().split('\n')
                if len(lines) >= 1:
                    # Last line should contain the results
                    data_line = lines[-1]
                    parts = data_line.split(',')
                    if len(parts) >= 5:
                        return {
                            'structure': pathlib.Path(structure).name,
                            'forcefield': pathlib.Path(forcefield).name,
                            'temperature': temperature,
                            'adsorbate': adsorbate,
                            'adsorption_enthalpy': float(parts[1]),
                            'henry_coefficient': float(parts[2]),
                            'basin_energy': float(parts[3]),
                            'transition_state_energy': float(parts[4]),
                            'barrier_energy': float(parts[4]) - float(parts[3]),
                            'computation_time': float(parts[5]) if len(parts) > 5 else elapsed_time,
                            'status': 'success'
                        }
            else:
                print(f"  Error: {result.stderr}")
                return {
                    'structure': pathlib.Path(structure).name,
                    'forcefield': pathlib.Path(forcefield).name,
                    'status': 'failed',
                    'error': result.stderr
                }

        except subprocess.TimeoutExpired:
            print(f"  Timeout after 300 seconds")
            return {
                'structure': pathlib.Path(structure).name,
                'forcefield': pathlib.Path(forcefield).name,
                'status': 'timeout'
            }
        except Exception as e:
            print(f"  Exception: {e}")
            return {
                'structure': pathlib.Path(structure).name,
                'forcefield': pathlib.Path(forcefield).name,
                'status': 'error',
                'error': str(e)
            }

        return None

    def batch_run(self, structures: List[pathlib.Path],
                  forcefields: List[pathlib.Path],
                  temperatures: List[float] = [298],
                  adsorbates: List[str] = ["Xe"],
                  output_file: str = "batch_results.csv") -> List[Dict]:
        """
        Run FaEB for all combinations of structures and forcefields

        Args:
            structures: List of structure files
            forcefields: List of forcefield files
            temperatures: List of temperatures to test
            adsorbates: List of adsorbates to test
            output_file: Output CSV file for results

        Returns:
            List of result dictionaries
        """
        results = []
        total = len(structures) * len(forcefields) * len(temperatures) * len(adsorbates)
        count = 0

        print(f"\nStarting batch run: {total} total calculations")
        print("=" * 60)

        for structure, forcefield, temp, ads in itertools.product(
            structures, forcefields, temperatures, adsorbates
        ):
            count += 1
            print(f"\n[{count}/{total}] Processing:")
            print(f"  Structure: {structure.name}")
            print(f"  Forcefield: {forcefield.name}")
            print(f"  Temperature: {temp}K")
            print(f"  Adsorbate: {ads}")

            result = self.run_faeb(structure, forcefield, temp, adsorbate=ads)
            if result:
                results.append(result)

        # Save results to CSV
        if results:
            self.save_results(results, output_file)

        return results

    def save_results(self, results: List[Dict], output_file: str):
        """
        Save results to CSV file

        Args:
            results: List of result dictionaries
            output_file: Output file path
        """
        if not results:
            print("No results to save")
            return

        # Get all unique keys
        fieldnames = set()
        for result in results:
            fieldnames.update(result.keys())
        fieldnames = sorted(list(fieldnames))

        with open(output_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)

        print(f"\nResults saved to: {output_file}")

    def print_summary(self, results: List[Dict]):
        """
        Print summary of batch run results

        Args:
            results: List of result dictionaries
        """
        print("\n" + "=" * 60)
        print("BATCH RUN SUMMARY")
        print("=" * 60)

        total = len(results)
        successful = sum(1 for r in results if r.get('status') == 'success')
        failed = sum(1 for r in results if r.get('status') == 'failed')
        timeout = sum(1 for r in results if r.get('status') == 'timeout')

        print(f"Total runs: {total}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Timeout: {timeout}")

        if successful > 0:
            successful_results = [r for r in results if r.get('status') == 'success']
            avg_barrier = sum(r['barrier_energy'] for r in successful_results) / successful
            print(f"\nAverage barrier energy: {avg_barrier:.2f} kJ/mol")


def main():
    """Main function for batch testing"""
    print("FaEB Batch Testing Automation")
    print("=" * 60)

    # Initialize batch runner
    runner = FaEBBatchRunner()

    # Find all structures and forcefields
    structures = runner.find_structures()
    forcefields = runner.find_forcefields()

    print(f"\nFound {len(structures)} structure(s):")
    for s in structures:
        print(f"  - {s}")

    print(f"\nFound {len(forcefields)} forcefield(s):")
    for f in forcefields:
        print(f"  - {f}")

    if not structures or not forcefields:
        print("\nError: No structures or forcefields found!")
        print("Make sure files exist in 'structure/' and 'forcefield/' directories")
        return

    # Run batch processing
    results = runner.batch_run(
        structures=structures,
        forcefields=forcefields,
        temperatures=[298, 323, 348],  # Multiple temperatures
        adsorbates=["Xe"],
        output_file=f"batch_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    )

    # Print summary
    runner.print_summary(results)


if __name__ == "__main__":
    main()
