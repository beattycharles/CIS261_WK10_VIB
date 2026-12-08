#Charles Beatty
#CIS261
#WK10 Vibe Coding

import os
import sys

STUDENT_FILE = "student_grades.txt"


def calculate_average(test1, test2, test3):
    return (test1 + test2 + test3) / 3


def calculate_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


class Student:
    def __init__(self, name, student_id, test1, test2, test3):
        self.name = name
        self.id = student_id
        self.test1 = test1
        self.test2 = test2
        self.test3 = test3
        self.average = calculate_average(test1, test2, test3)
        self.grade = calculate_grade(self.average)


def get_menu_choice():
    print("\nStudent Grade Calculator")
    print("1 - Add a student")
    print("2 - Display all students")
    print("3 - Display class statistics")
    print("4 - Search by student name")
    print("5 - Save records")
    print("Press ESC to save and exit")

    if not sys.stdin.isatty():
        return input("Choose an option: ").strip().lower()

    if os.name == "nt":
        import msvcrt

        print("Choose an option: ", end="", flush=True)
        choice = msvcrt.getwch()
    else:
        import termios
        import tty

        print("Choose an option: ", end="", flush=True)
        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)
    print()
    return choice.lower()


def prompt_for_text(prompt):
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be blank.")
        elif "|" in value or "\n" in value or "\r" in value:
            print("Please do not use the | character in this field.")
        else:
            return value


def prompt_for_score(test_number):
    while True:
        try:
            score = float(input(f"Enter Test {test_number} score (0-100): "))
        except ValueError:
            print("Enter a valid number.")
            continue

        if 0 <= score <= 100:
            return score
        print("Scores must be between 0 and 100.")


def add_student(students):
    name = prompt_for_text("Enter student name: ")
    student_id = prompt_for_text("Enter student ID: ")
    test1 = prompt_for_score(1)
    test2 = prompt_for_score(2)
    test3 = prompt_for_score(3)

    student = Student(name, student_id, test1, test2, test3)
    students.append(student)
    print(f"Added {name} with an average of {student.average:.2f} ({student.grade}).")


def display_students(students):
    if not students:
        print("There are no student records to display.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student.name,
            student.id,
            f"{student.test1:.2f}",
            f"{student.test2:.2f}",
            f"{student.test3:.2f}",
            f"{student.average:.2f}",
            student.grade,
        )
        for student in students
    ]
    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]
    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def display_statistics(students):
    if not students:
        print("Class statistics are unavailable because there are no student records.")
        return

    averages = [student.average for student in students]
    print(f"Highest average: {max(averages):.2f}")
    print(f"Lowest average:  {min(averages):.2f}")
    print(f"Class average:   {sum(averages) / len(averages):.2f}")


def search_students(students):
    search_name = input("Enter the student name to search for: ").strip().casefold()
    matches = [
        student for student in students
        if search_name in student.name.casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No students found matching '{search_name}'.")


def save_students(students, filename=STUDENT_FILE):
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for student in students:
                file.write(
                    f"{student.name}|{student.id}|"
                    f"{student.test1:.2f}|{student.test2:.2f}|"
                    f"{student.test3:.2f}|{student.average:.2f}|"
                    f"{student.grade}\n"
                )
    except OSError as error:
        print(f"Error saving student records to {filename}: {error}")
        return False

    print(f"Saved {len(students)} student record(s) to {filename}.")
    return True


def load_students(filename=STUDENT_FILE):
    students = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping malformed record on line {line_number}.")
                    continue

                name, student_id = fields[:2]
                try:
                    test1, test2, test3 = map(float, fields[2:5])
                except ValueError:
                    print(f"Skipping record with invalid scores on line {line_number}.")
                    continue

                if (
                    not name.strip()
                    or not student_id.strip()
                    or any(not 0 <= score <= 100 for score in (test1, test2, test3))
                ):
                    print(f"Skipping invalid student data on line {line_number}.")
                    continue

                students.append(Student(name, student_id, test1, test2, test3))
    except FileNotFoundError:
        print(f"No existing records file found at {filename}. Starting with an empty class.")
    except OSError as error:
        print(f"Error loading student records from {filename}: {error}")
        return []
    else:
        print(f"Loaded {len(students)} student record(s) from {filename}.")

    return students


def main():
    students = load_students()

    while True:
        try:
            choice = get_menu_choice()
            if choice == "\x1b" or choice == "esc":
                save_students(students)
                print("Goodbye.")
                break
            if choice == "1":
                add_student(students)
                save_students(students)
            elif choice == "2":
                display_students(students)
            elif choice == "3":
                display_statistics(students)
            elif choice == "4":
                search_students(students)
            elif choice == "5":
                save_students(students)
            elif choice:
                print("Invalid option. Choose 1, 2, 3, 4, or 5, or press ESC to exit.")
        except EOFError:
            print("\nInput ended. Saving records before exit.")
            save_students(students)
            break
        except KeyboardInterrupt:
            print("\nInterrupted. Saving records before exit.")
            save_students(students)
            break


if __name__ == "__main__":
    main()