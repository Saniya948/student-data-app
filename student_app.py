"""Student Data Application (stage 2): load, display and calculate each student's average mark."""
import csv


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


def student_label(student, position):
    """Return a name for the student: the name, the ID, or 'Student n' if the file has neither."""
    return student.get("name") or student.get("student_id") or f"Student {position}"


def display_students(students, score_columns, max_rows=20):
    """Print each student with the marks and the average mark."""
    if not students:
        print("No student records found.")
        return
    header = f"{'Student':<16}" + "".join(f"{column:>15}" for column in score_columns) + f"{'Average':>10}"
    print(header)
    print("-" * len(header))
    for position, student in enumerate(students[:max_rows], start=1):
        average = calculate_average(student, score_columns)
        marks = "".join(f"{student[column]:>15}" for column in score_columns)
        print(f"{student_label(student, position):<16}{marks}{average:>10.1f}")
    if len(students) > max_rows:
        print(f"... and {len(students) - max_rows} more students")


def main():
    students = load_students("students.csv")
    score_columns = find_score_columns(students)
    print(f"Loaded {len(students)} students with {len(score_columns)} mark columns\n")
    display_students(students, score_columns)


if __name__ == "__main__":
    main()
