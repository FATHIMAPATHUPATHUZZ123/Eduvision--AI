"""
seed_pdf_evaluator_test.py
----------------------------
Deletes ALL existing courses and seeds a fresh "Python Programming Fundamentals"
course perfectly matched to the rubric.json used by the PDF evaluator.

Run with:
    python seed_pdf_evaluator_test.py
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eduvision.settings')
django.setup()

from accounts.models import CustomUser
from courses.models import (
    Course, Module, Assignment, Enrollment,
    VideoLecture, StudyMaterial, Exam, Question, Choice,
    Submission, ExamResult, StudentAnswer, CertificateRequest,
    Rating, Payment, VideoProgress, SubtitleProgress,
    CourseSubtitle, SearchHistory, StudentInterest, CourseReport
)

print("=" * 60)
print("  EDUVISION — PDF Evaluator Test Seeder")
print("=" * 60)

# ─────────────────────────────────────────────────────────────
# STEP 1: Delete ALL existing courses (cascades to modules,
#         assignments, submissions, enrollments, exams, etc.)
# ─────────────────────────────────────────────────────────────
print("\n[1/4] Deleting all existing courses...")
deleted_count, _ = Course.objects.all().delete()
print(f"      ✓ Deleted {deleted_count} object(s) (courses + related data)")

# ─────────────────────────────────────────────────────────────
# STEP 2: Get or create an instructor user
# ─────────────────────────────────────────────────────────────
print("\n[2/4] Setting up instructor account...")

instructor = CustomUser.objects.filter(role='instructor').first()

if not instructor:
    # Try to find a superuser and promote them
    instructor = CustomUser.objects.filter(is_superuser=True).first()
    if instructor:
        instructor.role = 'instructor'
        instructor.save()
        print(f"      ✓ Promoted superuser '{instructor.username}' to instructor")
    else:
        # Create a brand new instructor
        instructor = CustomUser.objects.create_user(
            username='instructor_test',
            email='instructor@eduvision.test',
            password='Test@1234',
            role='instructor',
            first_name='Test',
            last_name='Instructor',
        )
        print(f"      ✓ Created instructor: username='instructor_test' / password='Test@1234'")
else:
    print(f"      ✓ Using existing instructor: '{instructor.username}'")

# ─────────────────────────────────────────────────────────────
# STEP 3: Create the Python Programming course
# ─────────────────────────────────────────────────────────────
print("\n[3/4] Creating 'Python Programming Fundamentals' course...")

course = Course.objects.create(
    title="Python Programming Fundamentals",
    description=(
        "A comprehensive beginner-to-intermediate Python course covering "
        "core concepts including data structures, OOP, file handling, exception "
        "management, and popular libraries like NumPy and Pandas. This course "
        "includes a PDF-based assignment evaluated by our AI engine."
    ),
    instructor=instructor,
    category="Programming",
    level="beginner",
    price=0.00,   # Free course — easy to enroll for testing
    status="published",
)
print(f"      ✓ Course created: '{course.title}' (ID: {course.pk}, Status: published, Free)")

# ── Module ─────────────────────────────────────────────────
module = Module.objects.create(
    course=course,
    title="Python Core Concepts",
    description="Covers all fundamental Python topics assessed in the final assignment.",
    order=1,
)
print(f"      ✓ Module created: '{module.title}' (ID: {module.pk})")

# ── Video Lectures (YouTube) ────────────────────────────────
videos = [
    ("Python Lists vs Tuples", "https://www.youtube.com/watch?v=W8KRzm-HUcc"),
    ("Python Functions Explained", "https://www.youtube.com/watch?v=9Os0o3wzS_I"),
    ("OOP in Python", "https://www.youtube.com/watch?v=JeznW_7DlB0"),
    ("Exception Handling in Python", "https://www.youtube.com/watch?v=NIWwJbo-9_8"),
    ("Python Dictionaries", "https://www.youtube.com/watch?v=daefaLgNkw0"),
    ("Python Modules & Packages", "https://www.youtube.com/watch?v=CqvZ3vGoGs8"),
    ("For & While Loops", "https://www.youtube.com/watch?v=6iF8Xb7Z3wQ"),
    ("File Handling in Python", "https://www.youtube.com/watch?v=Uh2ebFW8OYM"),
    ("Python Inheritance", "https://www.youtube.com/watch?v=RSl87lqOXDE"),
    ("NumPy & Pandas Intro", "https://www.youtube.com/watch?v=vmEHCJofslg"),
]
for order, (title, url) in enumerate(videos, 1):
    VideoLecture.objects.create(
        module=module,
        title=title,
        youtube_url=url,
        duration="10:00",
    )
print(f"      ✓ Created {len(videos)} video lectures")

# ── Exam (MCQ) ──────────────────────────────────────────────
exam = Exam.objects.create(
    course=course,
    module=module,
    title="Python Fundamentals Quiz",
    description="Test your knowledge of Python basics before submitting the assignment.",
    duration_minutes=20,
)

mcqs = [
    ("Which of these is MUTABLE in Python?",
     [("list", True), ("tuple", False), ("string", False), ("int", False)]),
    ("Which keyword defines a function in Python?",
     [("def", True), ("func", False), ("define", False), ("lambda only", False)]),
    ("What does OOP stand for?",
     [("Object-Oriented Programming", True), ("Open Output Processing", False),
      ("Ordered Object Protocol", False), ("Online Object Programming", False)]),
    ("Which block always executes in exception handling?",
     [("finally", True), ("try", False), ("except", False), ("raise", False)]),
    ("How are Python dictionaries enclosed?",
     [("Curly braces {}", True), ("Square brackets []", False),
      ("Parentheses ()", False), ("Angle brackets <>", False)]),
]

for order, (q_text, choices) in enumerate(mcqs, 1):
    question = Question.objects.create(exam=exam, text=q_text, order=order)
    for choice_text, is_correct in choices:
        Choice.objects.create(question=question, text=choice_text, is_correct=is_correct)

print(f"      ✓ Created exam '{exam.title}' with {len(mcqs)} MCQ questions")

# ── Assignment (PDF Submission) ─────────────────────────────
assignment = Assignment.objects.create(
    module=module,
    title="Python Programming Final Assignment",
    description=(
        "Submit your answers as a PDF file.\n\n"
        "Your PDF MUST follow this exact format for AI auto-evaluation:\n\n"
        "Q1: [copy the question text here]\n"
        "Answer: [your answer]\n\n"
        "Q2: [copy the question text here]\n"
        "Answer: [your answer]\n\n"
        "... (repeat for all 10 questions)\n\n"
        "Topics covered:\n"
        "1. List vs Tuple\n"
        "2. Python Functions\n"
        "3. OOP Principles\n"
        "4. Exception Handling (try/except/finally/raise)\n"
        "5. Python Dictionaries\n"
        "6. Modules & Packages\n"
        "7. While Loop vs For Loop\n"
        "8. File Handling & Modes\n"
        "9. Python Inheritance Types\n"
        "10. NumPy & Pandas"
    ),
)
print(f"      ✓ Assignment created: '{assignment.title}' (ID: {assignment.pk})")

# ─────────────────────────────────────────────────────────────
# STEP 4: Summary
# ─────────────────────────────────────────────────────────────
print("\n[4/4] Done! Here's your test setup summary:")
print("=" * 60)
print(f"  Course  : {course.title} (ID: {course.pk})")
print(f"  Status  : Published | Free | Level: Beginner")
print(f"  Module  : {module.title} (ID: {module.pk})")
print(f"  Videos  : {len(videos)} YouTube lectures")
print(f"  Exam    : '{exam.title}' — {len(mcqs)} MCQs")
print(f"  Assignment: '{assignment.title}' (ID: {assignment.pk})")
print()
print("  Instructor Account:")
print(f"    Username : {instructor.username}")
print()
print("  HOW TO TEST THE PDF EVALUATOR:")
print("  ─────────────────────────────")
print("  1. Log in as a STUDENT account")
print(f"  2. Go to: http://127.0.0.1:8000/courses/catalog/{course.pk}/")
print("  3. Click 'Enroll' (it's free)")
print("  4. Watch all videos (mark as complete)")
print("  5. Pass the MCQ exam (score >= 50%)")
print("  6. Go to the Assignment section and submit a PDF")
print()
print("  PDF FORMAT (critical — must match exactly):")
print("  ─────────────────────────────────────────────")
print("  Q1: Explain the difference between a list and a tuple in Python with suitable examples.")
print("  Answer: [your answer here]")
print()
print("  Q2: What are Python functions? Explain the types of functions in Python with examples.")
print("  Answer: [your answer here]")
print()
print("  ... (all 10 questions from rubric.json)")
print()
print("  A ready-to-use sample PDF has been generated at:")
print("  scratch/sample_python_assignment.py")
print("  (Run it to create a testable PDF in scratch/)")
print("=" * 60)

# ─────────────────────────────────────────────────────────────
# BONUS: Generate a helper script to create a sample PDF
# ─────────────────────────────────────────────────────────────
sample_pdf_script = '''"""
Generate a sample Python assignment PDF for testing the AI evaluator.
Run: python scratch/make_sample_pdf.py
Requires: pip install reportlab
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.units import cm
except ImportError:
    print("ReportLab not installed. Run: pip install reportlab")
    sys.exit(1)

output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample_python_assignment.pdf")

doc = SimpleDocTemplate(output_path, pagesize=A4,
                        rightMargin=2*cm, leftMargin=2*cm,
                        topMargin=2*cm, bottomMargin=2*cm)

styles = getSampleStyleSheet()
story = []

title = Paragraph("<b>Python Programming — Final Assignment</b>", styles["Title"])
story.append(title)
story.append(Spacer(1, 0.5*cm))

qa_pairs = [
    (
        "Q1: Explain the difference between a list and a tuple in Python with suitable examples.",
        "Answer: A list is mutable and uses square brackets like [1, 2, 3]. A tuple is immutable and uses parentheses like (1, 2, 3). Lists can be modified after creation while tuples cannot."
    ),
    (
        "Q2: What are Python functions? Explain the types of functions in Python with examples.",
        "Answer: Functions are reusable blocks of code defined using the def keyword. Types include built-in functions like print() and len(), and user-defined functions created by the programmer using def."
    ),
    (
        "Q3: Describe the concept of Object-Oriented Programming (OOP) in Python and explain any four OOP principles.",
        "Answer: OOP is a programming paradigm based on objects and classes. The four principles are Encapsulation which bundles data and methods together, Inheritance which allows child classes to reuse parent class code, Polymorphism where methods behave differently based on object type, and Abstraction which hides complex implementation details."
    ),
    (
        "Q4: What is exception handling in Python? Explain the use of try, except, finally, and raise statements.",
        "Answer: Exception handling manages runtime errors. The try block contains code that may raise an error. The except block handles the error. The finally block runs regardless of whether an error occurred. The raise statement is used to throw a custom exception manually."
    ),
    (
        "Q5: Explain Python dictionaries and their important methods with examples.",
        "Answer: Dictionaries are mutable collections of key-value pairs enclosed in curly braces {}. Important methods are .keys() which returns all keys, .values() which returns all values, and .items() which returns key-value pairs as tuples."
    ),
    (
        "Q6: What are Python modules and packages? Explain their advantages and usage.",
        "Answer: A module is a single Python file with reusable code. A package is a directory containing multiple modules with an __init__.py file. They promote code reusability, better organization, and namespace management."
    ),
    (
        "Q7: Differentiate between while loop and for loop in Python with examples.",
        "Answer: A for loop iterates over a sequence like a list or string a known number of times. A while loop continues executing as long as a condition remains true, used when the number of iterations is not known in advance."
    ),
    (
        "Q8: Explain file handling in Python and describe different file modes used while working with files.",
        "Answer: File handling allows reading from and writing to files using the open() function. File modes include r for reading, w for writing which overwrites existing content, a for appending new content, and r+ for both reading and writing."
    ),
    (
        "Q9: What is inheritance in Python? Explain different types of inheritance with examples.",
        "Answer: Inheritance allows a child class to acquire properties and methods from a parent class. Types include Single inheritance with one parent, Multiple inheritance with several parents, Multilevel inheritance forming a chain, and Hierarchical inheritance where one parent has multiple children."
    ),
    (
        "Q10: Explain the role of NumPy and Pandas in Python and mention their real-world applications.",
        "Answer: NumPy provides support for large multi-dimensional arrays and mathematical functions. Pandas provides data structures like DataFrames for data manipulation and analysis. Both are widely used in data science, machine learning, and statistical analysis."
    ),
]

for q_text, a_text in qa_pairs:
    story.append(Paragraph(q_text, styles["Normal"]))
    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph(a_text, styles["Normal"]))
    story.append(Spacer(1, 0.4*cm))

doc.build(story)
print(f"Sample PDF created at: {output_path}")
print("Upload this file as your assignment submission to test the AI evaluator!")
'''

scratch_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scratch')
os.makedirs(scratch_dir, exist_ok=True)
with open(os.path.join(scratch_dir, 'make_sample_pdf.py'), 'w', encoding='utf-8') as f:
    f.write(sample_pdf_script)
print("\n  ✓ Helper script written to: scratch/make_sample_pdf.py")
print("    Run it to generate a sample testable PDF assignment.")
