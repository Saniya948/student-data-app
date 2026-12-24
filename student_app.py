"""Student Data Application (stage 1): load student records from a CSV file and display them."""
import csv


def load_students(path):
    """Read a CSV file and return a list of dictionaries, one per student."""
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def display_students(students, max_rows=20):
    """Print the student records as a simple table."""
    if not students:
        print("No student records found.")
        return
    columns = list(students[0].keys())
    print(" | ".join(f"{column:<14}" for column in columns))
    print("-" * (17 * len(columns)))
    for student in students[:max_rows]:
        print(" | ".join(f"{student[column]:<14}" for column in columns))
    if len(students) > max_rows:
        print(f"... and {len(students) - max_rows} more students")


def main():
    students = load_students("students.csv")
    print(f"Loaded {len(students)} students\n")
    display_students(students)


if __name__ == "__main__":
    main()
