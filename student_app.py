"""Student Data Application.

Loads student marks from a CSV file, shows each student's average mark and
pass/fail status, and prints a short summary of the class performance.

Usage:
    python student_app.py [csv_file] [pass_mark]
Example:
    python student_app.py students.csv 50
"""
import csv
import os
import sys

DEFAULT_FILE = "students.csv"
DEFAULT_PASS_MARK = 50.0


def load_students(path):
    """Read a CSV file and return a list of dictionaries, one per student."""
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def find_score_columns(students):
    """Return the names of the columns that hold marks (the name contains 'score' or 'mark')."""
    if not students:
        return []
    return [name for name in students[0] if "score" in name.lower() or "mark" in name.lower()]


def calculate_average(student, score_columns):
    """Return the average of one student's marks."""
    scores = [float(student[column]) for column in score_columns]
    return sum(scores) / len(scores)


def determine_status(average, pass_mark=DEFAULT_PASS_MARK):
    """Return 'Pass' if the average reaches the pass mark, otherwise 'Fail'."""
    return "Pass" if average >= pass_mark else "Fail"


def student_label(student, position):
    """Return a name for the student: the name, the ID, or 'Student n' if the file has neither."""
    return student.get("name") or student.get("student_id") or f"Student {position}"


def analyse_students(students, score_columns, pass_mark=DEFAULT_PASS_MARK):
    """Return one result dictionary per student: label, marks, average and status."""
    results = []
    for position, student in enumerate(students, start=1):
        average = calculate_average(student, score_columns)
        results.append({
            "label": student_label(student, position),
            "marks": [student[column] for column in score_columns],
            "average": average,
            "status": determine_status(average, pass_mark),
        })
    return results


def summarise(results):
    """Return the class summary: counts, pass rate, class average, best and weakest student."""
    total = len(results)
    passed = sum(1 for result in results if result["status"] == "Pass")
    best = max(results, key=lambda result: result["average"])
    weakest = min(results, key=lambda result: result["average"])
    return {
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "pass_rate": passed / total * 100,
        "class_average": sum(result["average"] for result in results) / total,
        "highest": (best["label"], best["average"]),
        "lowest": (weakest["label"], weakest["average"]),
    }


def display_students(results, score_columns, max_rows=20):
    """Print each student with the marks, the average mark and the pass/fail status."""
    header = f"{'Student':<16}" + "".join(f"{column:>15}" for column in score_columns) + f"{'Average':>10}{'Status':>8}"
    print(header)
    print("-" * len(header))
    for result in results[:max_rows]:
        marks = "".join(f"{mark:>15}" for mark in result["marks"])
        print(f"{result['label']:<16}{marks}{result['average']:>10.1f}{result['status']:>8}")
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
    print(f"Highest average    : {summary['highest'][1]:.1f} ({summary['highest'][0]})")
    print(f"Lowest average     : {summary['lowest'][1]:.1f} ({summary['lowest'][0]})")


def main(argv=None):
    """Run the application. Optional arguments: the CSV file and the pass mark."""
    args = sys.argv[1:] if argv is None else argv
    path = args[0] if len(args) > 0 else DEFAULT_FILE
    pass_mark = float(args[1]) if len(args) > 1 else DEFAULT_PASS_MARK

    if not os.path.exists(path):
        print(f"File not found: {path}")
        return

    students = load_students(path)
    score_columns = find_score_columns(students)
    if not students or not score_columns:
        print("The file has no student records or no mark columns.")
        return

    print(f"Loaded {len(students)} students with {len(score_columns)} mark columns\n")
    results = analyse_students(students, score_columns, pass_mark)
    display_students(results, score_columns)
    display_summary(summarise(results), pass_mark)


if __name__ == "__main__":
    main()
