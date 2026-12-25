# Student Data Application

![Tests](https://github.com/Saniya948/student-data-app/actions/workflows/tests.yml/badge.svg)

A small command-line program for a college. It reads student marks from a CSV file, shows each student's average mark and whether they passed or failed, and prints a short summary of the class.

## What it does
- Loads a student dataset from a CSV file
- Shows every student with their marks, average mark and **Pass** or **Fail**
- Prints a summary: number of students, passed, failed, pass rate, class average, highest and lowest average
- Skips a student whose marks are invalid and reports the reason, instead of stopping
- Shows a clear message (and exits with code 1) for a missing or unreadable file, a wrong pass mark, or a file without marks

## Requirements
- Python 3.9 or later
- No extra packages (standard library only)

## Setup
1. Install Python from [python.org](https://www.python.org/downloads/) and check it with `python --version`.
2. Download or clone the repository:
   ```
   git clone https://github.com/Saniya948/student-data-app.git
   cd student-data-app
   ```
   (On Mac or Linux use `python3` instead of `python` if `python` is not found.)

## Usage
```
python student_app.py [csv_file] [pass_mark]
```
| Argument | Meaning | Default |
|---|---|---|
| `csv_file` | The file with the student marks | `students.csv` |
| `pass_mark` | The average needed to pass (0 to 100) | `50` |

Examples:
```
python student_app.py                      # students.csv, pass mark 50
python student_app.py students.csv 60      # pass mark 60
python student_app.py my_class.csv         # another file
```

### Input file format
A CSV file with one row per student and a header row. A column is treated as a mark if its name contains `score` or `mark` (for example `math_score` or `Writing mark`). Marks must be numbers from 0 to 100. `name` or `student_id` columns are used to label the students; if neither exists the students are numbered.
```
student_id,name,math_score,reading_score,writing_score
S001,Aisha Khan,78,82,80
S002,Omar Hassan,65,70,68
```

### Example output
```
Loaded 20 students with 3 mark columns

Student              math_score  reading_score  writing_score   Average  Status
-------------------------------------------------------------------------------
Aisha Khan                   78             82             80      80.0    Pass
...
SUMMARY
-------
Pass mark          : 50
Number of students : 20
Passed             : 14
Failed             : 6
Pass rate          : 70.0%
Class average      : 60.8
Highest average    : 94.3 (Tariq Mansour)
Lowest average     : 31.0 (Amal Yousef)
```

## Handling of wrong input
| Problem | What the program does |
|---|---|
| File does not exist, is a folder, or is not a text file | Prints `Error: ...` and exits with code 1 |
| Pass mark is not a number or not between 0 and 100 | Prints `Error: ...` and exits with code 1 |
| File has no students or no mark columns | Prints `Error: ...` and exits with code 1 |
| A mark is missing, not a number, or outside 0 to 100 | Skips that student, lists the row and reason in a warning, and reports the others |

## Running the tests
```
python -m unittest discover -s tests -t . -v
```
The 33 unit tests cover normal cases, boundary cases (for example an average of exactly 50) and invalid input.

## Code quality
The code follows PEP 8. To check it:
```
python -m pip install pycodestyle
python -m pycodestyle student_app.py tests
```

## Continuous integration
A GitHub Actions workflow (`.github/workflows/tests.yml`) runs the style check and the unit tests on Python 3.11, 3.12 and 3.13 every time code is pushed or a pull request is opened.

## Project structure
| File | Purpose |
|---|---|
| `student_app.py` | The application |
| `students.csv` | Sample data (made-up students) |
| `tests/test_student_app.py` | Unit tests |
| `.github/workflows/tests.yml` | Automatic testing on GitHub |

## Limitations
No graphical interface; marks must use a full stop for decimals (for example `72.5`); all mark columns count equally towards the average.
