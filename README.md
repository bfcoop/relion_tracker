# relion_tracker
Track metrics from RELION optimiser STAR files directly in the terminal.

--------------------------------------------------------------------------

**Motivation**

RELION stores useful convergence statistics in the *_optimiser.star
files. Inspecting these values typically requires repeated grep,
awk, or custom scripts.
relion_tracker provides a lightweight terminal-based way to visualize
these metrics across iterations.

--------------------------------------------------------------------------
**Features**

- Extract variables from RELION run_itXXX_optimiser.star files
- Plot values across iterations in the terminal
- Automatic iteration detection
- Multiple variable support
- Overlay mode for comparing variables
- No dependencies beyond Python standard library

--------------------------------------------------------------------------
**Installation** 

`git clone https://github.com/bfcoop/relion_tracker.git`

`cd relion_tracker`

`chmod +x relion_tracker.py`


--------------------------------------------------------------------------
**Dependencies**

relion_tracker uses only the Python standard library and requires no
additional packages.

Tested with Python 3.8+.

--------------------------------------------------------------------------

**Usage**

`relion_tracker JOBDIR --var VARIABLE [VARIABLE ...]`

Required arguments:

| Argument | Description                                                      |
| -------- | ---------------------------------------------------------------- |
| `JOBDIR` | RELION job directory containing `run_itXXX_optimiser.star` files |
| `--var`  | One or more STAR variables to track                              |

Example variables for plotting include: 
- `_rlnChangesOptimalClasses` 
- `_rlnChangesOptimalOffsets`
- `_rlnChangesOptimalOrientations`


Optional Arguments: 

| Argument              | Description                                       |
| --------------------- | ------------------------------------------------- |
| `--iters START END`   | Restrict analysis to a subset of iterations       |
| `--overlay`           | Overlay multiple variables on a normalized plot   |
| `--width WIDTH`       | Plot width in characters (default: 80)            |
| `--height HEIGHT`     | Plot height in characters (default: 12)           |
| `--template TEMPLATE` | Custom filename template for optimiser STAR files |
| `--version`           | Print version information                         |
| `-h`, `--help`        | Show command-line help                            |


--------------------------------------------------------------------------
**Examples**

1. Plot a single variable across all iterations:

`relion_tracker.py Class2D/jobXXX --var _rlnChangesOptimalClasses`

<img width="252" height="329" alt="Screenshot 2026-06-01 at 18 18 44" src="https://github.com/user-attachments/assets/57d58f91-98cd-4ef3-a3e6-199a26f3abdb" />


2. Plot a single variable across a subset of iterations:

`relion_tracker.py Class2D/jobXXX --iters 3 25 --var _rlnChangesOptimalClasses`
    

<img width="252" height="329" alt="Screenshot 2026-06-01 at 18 24 05" src="https://github.com/user-attachments/assets/31d959b5-ae1f-4729-9156-578e2396b300" />


3. Plot multiple variables:

`relion_tracker.py Class2D/jobXXX --var _rlnChangesOptimalClasses _rlnChangesOptimalOffsets --iters 1 25`

<img width="258" height="616" alt="Screenshot 2026-06-01 at 18 05 59" src="https://github.com/user-attachments/assets/d71c120d-b789-4337-9547-e619fee6e5c8" />


4. Overlay Variables

`relion_tracker.py Class2D/jobXXX --var _rlnChangesOptimalClasses _rlnChangesOptimalOffsets _rlnChangesOptimalOrientations --iters 1 25 --overlay`
    
<img width="583" height="320" alt="Screenshot 2026-06-01 at 18 15 08" src="https://github.com/user-attachments/assets/8daa6a15-f0ad-4b95-bac7-d28ed8e3113b" />


--------------------------------------------------------------------------
**Licensing** 

Distributed under the MIT License. Please see LICENSE for details. 

--------------------------------------------------------------------------
**Citation** 

If you use relion_tracker in your work, please cite:
Cooper, B. F. (2026). bfcoop/relion_tracker: relion_tracker v0.1.0 (v0.1.0). Zenodo. https://doi.org/10.5281/zenodo.20735635
