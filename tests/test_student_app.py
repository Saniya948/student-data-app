"""Unit tests for the Student Data Application."""
import contextlib
import io
import os
import tempfile
import unittest

import student_app

GOOD_CSV = (
    "name,math_score,reading_score,writing_score\n"
    "Aisha,78,82,80\n"
    "Omar,65,70,68\n"
    "Yusuf,45,50,47\n"
)
SCORES = ["math_score", "reading_score", "writing_score"]


def student(math, reading, writing):
    """Return one student record as the program reads it from a file."""
    return {
        "name": "Test",
        "math_score": math,
        "reading_score": reading,
        "writing_score": writing,
    }


def many_students(count):
    """Return CSV text with the given number of students."""
    header = "name,math_score,reading_score,writing_score\n"
    return header + "".join(f"S{i},50,50,50\n" for i in range(count))


def result(label, average, status):
    """Return one analysed student, as used by the summary."""
    return {"label": label, "average": average, "status": status}


class FileTestCase(unittest.TestCase):
    """Base class: gives every test a temporary folder to write files in."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def write_file(self, text, name="students.csv"):
        path = os.path.join(self.folder.name, name)
        with open(path, "w", encoding="utf-8", newline="") as file:
            file.write(text)
        return path

    def run_main(self, arguments):
        """Run the program; return (return value, everything it printed)."""
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            with contextlib.redirect_stderr(output):
                code = student_app.main(arguments)
        return code, output.getvalue()


class NormalCaseTests(FileTestCase):
    """Typical, valid input."""

    def test_average_of_normal_marks(self):
        marks = student("60", "48", "52")
        average = student_app.calculate_average(marks, SCORES)
        self.assertAlmostEqual(average, 53.3333, places=3)

    def test_pass_and_fail_status(self):
        self.assertEqual(student_app.determine_status(75.0), "Pass")
        self.assertEqual(student_app.determine_status(30.0), "Fail")

    def test_find_score_columns(self):
        row = {"name": "A", "gender": "f", "math score": "1",
               "writing_mark": "2"}
        found = student_app.find_score_columns([row])
        self.assertEqual(found, ["math score", "writing_mark"])

    def test_load_students_reads_every_row(self):
        students = student_app.load_students(self.write_file(GOOD_CSV))
        self.assertEqual(len(students), 3)
        self.assertEqual(students[0]["name"], "Aisha")

    def test_summary_counts_and_average(self):
        results = [
            result("A", 80.0, "Pass"),
            result("B", 60.0, "Pass"),
            result("C", 40.0, "Fail"),
        ]
        summary = student_app.summarise(results)
        self.assertEqual((summary["total"], summary["passed"]), (3, 2))
        self.assertEqual(summary["failed"], 1)
        self.assertAlmostEqual(summary["pass_rate"], 66.667, places=2)
        self.assertAlmostEqual(summary["class_average"], 60.0)
        self.assertEqual(summary["highest"][0], "A")

    def test_program_shows_table_and_summary(self):
        path = self.write_file(GOOD_CSV)
        _, printed = self.run_main([path, "50"])
        for text in ("Aisha", "80.0", "SUMMARY", "Pass rate", "66.7%"):
            self.assertIn(text, printed)


class BoundaryCaseTests(FileTestCase):
    """Values on the edge of what is allowed."""

    def test_average_exactly_at_the_pass_mark_passes(self):
        self.assertEqual(student_app.determine_status(50.0, 50.0), "Pass")

    def test_average_just_below_the_pass_mark_fails(self):
        self.assertEqual(student_app.determine_status(49.99, 50.0), "Fail")

    def test_lowest_and_highest_possible_marks(self):
        lowest = student("0", "0", "0")
        highest = student("100", "100", "100")
        low = student_app.calculate_average(lowest, SCORES)
        high = student_app.calculate_average(highest, SCORES)
        self.assertEqual((low, high), (0.0, 100.0))

    def test_extreme_pass_marks(self):
        self.assertEqual(student_app.determine_status(0.0, 0.0), "Pass")
        self.assertEqual(student_app.determine_status(100.0, 100.0), "Pass")
        self.assertEqual(student_app.determine_status(99.9, 100.0), "Fail")

    def test_single_student_is_highest_and_lowest(self):
        summary = student_app.summarise([result("Only", 70.0, "Pass")])
        self.assertEqual(summary["highest"], summary["lowest"])

    def test_table_shows_at_most_20_students(self):
        path = self.write_file(many_students(21))
        _, printed = self.run_main([path])
        self.assertIn("... and 1 more students", printed)

    def test_exactly_20_students_are_all_shown(self):
        path = self.write_file(many_students(20))
        _, printed = self.run_main([path])
        self.assertNotIn("more students", printed)


class InvalidInputTests(FileTestCase):
    """Wrong input must give a clear message and must never crash."""

    def test_non_numeric_mark_is_rejected(self):
        with self.assertRaises(ValueError):
            student_app.calculate_average(student("abc", "50", "50"), SCORES)

    def test_blank_mark_is_rejected(self):
        with self.assertRaises(ValueError):
            student_app.calculate_average(student("", "50", "50"), SCORES)

    def test_missing_mark_is_rejected(self):
        with self.assertRaises(ValueError):
            student_app.calculate_average(student(None, "50", "50"), SCORES)

    def test_mark_above_100_is_rejected(self):
        with self.assertRaises(ValueError):
            student_app.calculate_average(student("150", "50", "50"), SCORES)

    def test_negative_mark_is_rejected(self):
        with self.assertRaises(ValueError):
            student_app.calculate_average(student("-5", "50", "50"), SCORES)

    def test_summary_of_nothing_is_rejected(self):
        with self.assertRaises(ValueError):
            student_app.summarise([])

    def test_missing_file_gives_an_error_message(self):
        code, printed = self.run_main(["no_such_file.csv"])
        self.assertEqual(code, 1)
        self.assertIn("not found", printed.lower())

    def test_pass_mark_that_is_not_a_number(self):
        code, printed = self.run_main([self.write_file(GOOD_CSV), "abc"])
        self.assertEqual(code, 1)
        self.assertIn("not a number", printed)

    def test_pass_mark_outside_0_to_100(self):
        code, _ = self.run_main([self.write_file(GOOD_CSV), "150"])
        self.assertEqual(code, 1)

    def test_file_with_no_students(self):
        path = self.write_file("name,math_score\n")
        code, _ = self.run_main([path])
        self.assertEqual(code, 1)

    def test_a_folder_instead_of_a_file(self):
        code, _ = self.run_main([self.folder.name])
        self.assertEqual(code, 1)

    def test_file_that_is_not_text(self):
        path = os.path.join(self.folder.name, "picture.csv")
        with open(path, "wb") as file:
            file.write(b"\xff\xfe\x00\x80\x81")
        code, _ = self.run_main([path])
        self.assertEqual(code, 1)

    def test_bad_row_is_skipped_and_reported(self):
        text = GOOD_CSV + "Zed,n/a,50,50\n"
        code, printed = self.run_main([self.write_file(text)])
        self.assertEqual(code, 0)
        self.assertIn("Aisha", printed)
        self.assertIn("skipped", printed)


class NewFunctionTests(FileTestCase):
    """Tests for the functions added during the quality improvements."""

    def test_parse_mark_accepts_valid_marks(self):
        self.assertEqual(student_app.parse_mark("0"), 0.0)
        self.assertEqual(student_app.parse_mark(" 55.5 "), 55.5)
        self.assertEqual(student_app.parse_mark("100"), 100.0)

    def test_parse_mark_rejects_invalid_marks(self):
        for bad in ("abc", "", None, "100.1", "-0.1", "nan"):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    student_app.parse_mark(bad)

    def test_error_message_names_the_column(self):
        with self.assertRaises(ValueError) as context:
            student_app.calculate_average(student("x", "50", "50"), SCORES)
        self.assertIn("math_score", str(context.exception))

    def test_read_arguments_defaults_and_values(self):
        defaults = student_app.read_arguments([])
        given = student_app.read_arguments(["a.csv", "60"])
        self.assertEqual(defaults, ("students.csv", 50.0))
        self.assertEqual(given, ("a.csv", 60.0))

    def test_read_arguments_rejects_a_bad_pass_mark(self):
        for bad in ("abc", "101", "-1"):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    student_app.read_arguments(["a.csv", bad])

    def test_analyse_students_separates_good_and_bad_rows(self):
        rows = [student("60", "60", "60"), student("x", "1", "1")]
        results, problems = student_app.analyse_students(rows, SCORES, 50.0)
        self.assertEqual(len(results), 1)
        self.assertEqual(problems[0][0], 3)

    def test_successful_run_returns_zero(self):
        code, _ = self.run_main([self.write_file(GOOD_CSV)])
        self.assertEqual(code, 0)


if __name__ == "__main__":
    unittest.main()
