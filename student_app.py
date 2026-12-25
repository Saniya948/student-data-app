"""Student Data Application.

Loads student marks from a CSV file, shows each student's average mark and
pass/fail status, and prints a short summary of the class performance.

Usage:
    python student_app.py [csv_file] [pass_mark]
Example:
    python student_app.py students.csv 50
"""
import csv
import sys

DEFAULT_FILE = "students.csv"
DEFAULT_PASS_MARK = 50.0
MIN_MARK = 0.0
MAX_MARK = 100.0
MAX_ROWS_SHOWN = 20
SCORE_KEYWORDS = ("score", "mark")


def load_students(path):
    """Return the rows of a CSV file as a list of dictionaries.

    Raises OSError if the file cannot be opened and ValueError if the
    content is not valid CSV text.
    """
    try:
        with open(path, newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except UnicodeDecodeError as error:
        raise ValueError("the file is not a text (CSV) file") from error
    except csv.Error as error:
        raise ValueError(f"the file is not valid CSV: {error}") from error


def find_score_columns(students):
    """Return the names of the columns that hold marks."""
    if not students:
        return []
    return [
        name for name in students[0]
        if any(word in name.lower() for word in SCORE_KEYWORDS)
    ]


def parse_mark(value):
    """Convert a mark to a number from 0 to 100, or raise ValueError."""
    if value is None or str(value).strip() == "":
        raise ValueError("the mark is missing")
    try:
        mark = float(value)
    except ValueError:
        raise ValueError(f"'{value}' is not a number") from None
    if not MIN_MARK <= mark <= MAX_MARK:
        raise ValueError(
            f"{mark:g} is outside the range {MIN_MARK:g} to {MAX_MARK:g}"
        )
    return mark


def calculate_average(student, score_columns):
    """Return the average of one student's marks.

    Raises ValueError, naming the column, if a mark is missing, not a
    number, or outside the range 0 to 100.
    """
    if not score_columns:
        raise ValueError("there are no mark columns")
    marks = []
    for column in score_columns:
        try:
            marks.append(parse_mark(student.get(column)))
        except ValueError as error:
            raise ValueError(f"{column}: {error}") from None
    return sum(marks) / len(marks)


def determine_status(average, pass_mark=DEFAULT_PASS_MARK):
    """Return 'Pass' if the average reaches the pass mark, else 'Fail'."""
    return "Pass" if average >= pass_mark else "Fail"


def student_label(student, position):
    """Return the student's name, ID, or 'Student n' if neither exists."""
    name = student.get("name") or student.get("student_id")
    return name or f"Student {position}"


def analyse_students(students, score_columns, pass_mark=DEFAULT_PASS_MARK):
    """Return (results, problems) for a list of students.

    A student with an invalid mark is skipped and reported in problems as
    (row number in the file, label, reason), so one bad row cannot stop
    the whole report.
    """
    results, problems = [], []
    for position, student in enumerate(students, start=1):
        label = student_label(student, position)
        try:
            average = calculate_average(student, score_columns)
        except ValueError as error:
            problems.append((position + 1, label, str(error)))
            continue
        results.append({
            "label": label,
            "marks": [student[column] for column in score_columns],
            "average": average,
            "status": determine_status(average, pass_mark),
        })
    return results, problems


def summarise(results):
    """Return the class summary for a non-empty list of results."""
    if not results:
        raise ValueError("there are no valid students to summarise")
    total = len(results)
    passed = sum(1 for result in results if result["status"] == "Pass")
    best = max(results, key=lambda result: result["average"])
    weakest = min(results, key=lambda result: result["average"])
    return {
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "pass_rate": passed / total * 100,
        "class_average": sum(r["average"] for r in results) / total,
        "highest": (best["label"], best["average"]),
        "lowest": (weakest["label"], weakest["average"]),
    }


def format_header(score_columns):
    """Return the header line of the student table."""
    columns = "".join(f"{name:>15}" for name in score_columns)
    return f"{'Student':<16}{columns}{'Average':>10}{'Status':>8}"


def format_row(result):
    """Return one line of the student table."""
    marks = "".join(f"{mark:>15}" for mark in result["marks"])
    return (
        f"{result['label']:<16}{marks}"
        f"{result['average']:>10.1f}{result['status']:>8}"
    )


def display_students(results, score_columns, max_rows=MAX_ROWS_SHOWN):
    """Print each student with the marks, average and pass/fail status."""
    header = format_header(score_columns)
    print(header)
    print("-" * len(header))
    for result in results[:max_rows]:
        print(format_row(result))
    if len(results) > max_rows:
        print(f"... and {len(results) - max_rows} more students")


def display_summary(summary, pass_mark):
    """Print the class summary."""
    print("\nSUMMARY")
    print("-------")
    print(f"Pass mark          : {pass_mark:.0f}")
    print(f"Number of students : {summary['total']}")
    print(f"Passed             : {summary['passed']}")
    print(f"Failed             : {summary['failed']}")
    print(f"Pass rate          : {summary['pass_rate']:.1f}%")
    print(f"Class average      : {summary['class_average']:.1f}")
    print(f"Highest average    : {summary['highest'][1]:.1f} "
          f"({summary['highest'][0]})")
    print(f"Lowest average     : {summary['lowest'][1]:.1f} "
          f"({summary['lowest'][0]})")


def display_problems(problems):
    """Print the rows that were skipped and the reason for each."""
    if not problems:
        return
    print(f"\nWARNING: {len(problems)} row(s) skipped because of "
          "invalid marks:")
    for row_number, label, reason in problems:
        print(f"  row {row_number} ({label}): {reason}")


def read_arguments(args):
    """Return (file path, pass mark) from the command-line arguments.

    Raises ValueError if the pass mark is not a number from 0 to 100.
    """
    path = args[0] if len(args) > 0 else DEFAULT_FILE
    if len(args) < 2:
        return path, DEFAULT_PASS_MARK
    try:
        pass_mark = float(args[1])
    except ValueError:
        raise ValueError(
            f"the pass mark '{args[1]}' is not a number"
        ) from None
    if not MIN_MARK <= pass_mark <= MAX_MARK:
        raise ValueError(
            f"the pass mark must be between {MIN_MARK:g} and {MAX_MARK:g}"
        )
    return path, pass_mark


def report_error(message):
    """Print an error message and return the exit code 1."""
    print(f"Error: {message}", file=sys.stderr)
    return 1


def main(argv=None):
    """Run the application and return 0 on success, 1 on an error."""
    args = sys.argv[1:] if argv is None else argv
    try:
        path, pass_mark = read_arguments(args)
    except ValueError as error:
        return report_error(error)

    try:
        students = load_students(path)
    except FileNotFoundError:
        return report_error(f"file not found: {path}")
    except (OSError, ValueError) as error:
        return report_error(f"cannot read {path}: {error}")

    score_columns = find_score_columns(students)
    if not students or not score_columns:
        return report_error(
            "the file has no student records or no mark columns"
        )

    results, problems = analyse_students(students, score_columns, pass_mark)
    if not results:
        display_problems(problems)
        return report_error("no student has valid marks")

    print(f"Loaded {len(students)} students with "
          f"{len(score_columns)} mark columns\n")
    display_students(results, score_columns)
    display_summary(summarise(results), pass_mark)
    display_problems(problems)
    return 0


if __name__ == "__main__":
    sys.exit(main())
