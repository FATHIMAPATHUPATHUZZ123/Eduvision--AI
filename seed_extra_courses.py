import os
import django
import sys
import json

# Setup Django
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eduvision.settings')
django.setup()

from courses.models import Course, Module, VideoLecture, Exam, Question, Choice, Assignment
from django.contrib.auth import get_user_model

User = get_user_model()

# ── Instructor ─────────────────────────────────────────────────────────────────
instructor, created = User.objects.get_or_create(
    username='bito123',
    defaults={
        'first_name': 'Bito',
        'last_name': 'Instructor',
        'email': 'bito@example.com',
        'role': 'instructor'
    }
)
if created:
    instructor.set_password('instructor123')
    instructor.save()
    print("Created instructor 'bito123'")
else:
    print("Using existing instructor 'bito123'")

# ── Delete ALL existing courses ────────────────────────────────────────────────
deleted_count, _ = Course.objects.all().delete()
print(f"\nDeleted all existing courses ({deleted_count} records removed)\n")

# ── Course definitions ─────────────────────────────────────────────────────────
courses_data = [
    {
        'title': 'Python Programming Masterclass',
        'description': (
            'Master Python from the ground up — variables, data structures, '
            'OOP, file handling, exception handling, and real-world projects.'
        ),
        'category': 'development',
        'level': 'beginner',
        'price': 0.00,
        'thumbnail': 'course_thumbnails/python.png',
        'status': 'published',
        'videos': [
            {'title': 'Python Basics: Variables, Data Types & Control Flow',
             'file': 'videos/sample_30s.mp4', 'youtube_url': 'https://www.youtube.com/watch?v=_uQrJ0TkZlc', 'duration': '0:30'},
            {'title': 'Python OOP: Classes, Inheritance & Exception Handling',
             'file': 'videos/sample_60s.mp4', 'youtube_url': 'https://www.youtube.com/watch?v=JeznW_7DlB0', 'duration': '1:00'},
        ],
        'assignment': {
            'title': 'Python Concepts Assignment',
            'description': (
                'Answer the assignment questions shown below and submit your '
                'responses as a PDF. Each question must follow the format:\n'
                'Q1: <question>\nAnswer: <your answer>\nQ2: ... etc.'
            ),
        },
        'exam': {
            'title': 'Python Certification Exam',
            'questions': [
                {"q": "What is the correct way to declare a variable in Python?",
                 "a": "my_var = 10",
                 "w": ["var my_var = 10", "int my_var = 10", "declare my_var = 10"]},
                {"q": "Which data structure in Python is ordered, mutable, and allows duplicate values?",
                 "a": "List",
                 "w": ["Set", "Tuple", "Dictionary"]},
                {"q": "What is the difference between a list and a tuple in Python?",
                 "a": "Lists are mutable; tuples are immutable",
                 "w": ["Lists use (), tuples use []", "Tuples allow duplicates, lists do not", "There is no difference"]},
                {"q": "What keyword is used to define a function in Python?",
                 "a": "def",
                 "w": ["function", "fun", "define"]},
                {"q": "What does OOP stand for?",
                 "a": "Object-Oriented Programming",
                 "w": ["Open Operational Program", "Output-Oriented Process", "Object Output Protocol"]},
                {"q": "Which block is used to handle exceptions in Python?",
                 "a": "try-except",
                 "w": ["if-else", "for-while", "switch-case"]},
                {"q": "What is the output of type([]) in Python?",
                 "a": "<class 'list'>",
                 "w": ["<class 'tuple'>", "<class 'dict'>", "<class 'set'>"]},
                {"q": "How do you open a file for reading in Python?",
                 "a": "open('file.txt', 'r')",
                 "w": ["read('file.txt')", "file.open('file.txt')", "load('file.txt')"]},
                {"q": "What is inheritance in Python OOP?",
                 "a": "A mechanism where a child class acquires properties and behaviors of a parent class",
                 "w": ["A function that returns multiple values", "A way to import external modules", "A method for sorting data"]},
                {"q": "Which of the following is used to import a module in Python?",
                 "a": "import",
                 "w": ["include", "require", "using"]},
            ],
        },
        'rubric_slug': 'python_programming_masterclass',
        'rubric': {
            "course": "Python Programming Masterclass",
            "questions": [
                {
                    "question_no": 1,
                    "question": "Explain the difference between a list and a tuple in Python.",
                    "expected_answer": (
                        "A list is mutable, meaning it can be changed after creation, and uses square brackets []. "
                        "A tuple is immutable, meaning it cannot be changed once created, and uses parentheses (). "
                        "Lists are suitable for collections that need modification; tuples for fixed data."
                    ),
                    "max_marks": 20
                },
                {
                    "question_no": 2,
                    "question": "What is exception handling in Python and why is it important?",
                    "expected_answer": (
                        "Exception handling allows the program to handle runtime errors gracefully using "
                        "try, except, else, and finally blocks. It prevents the program from crashing "
                        "unexpectedly and allows developers to respond to errors in a controlled manner."
                    ),
                    "max_marks": 20
                },
                {
                    "question_no": 3,
                    "question": "Describe the concept of Object-Oriented Programming (OOP) in Python.",
                    "expected_answer": (
                        "OOP is a programming paradigm that organizes software design around objects and classes. "
                        "The four key principles are Encapsulation (hiding internal state), Inheritance (a child class "
                        "deriving from a parent), Polymorphism (same interface, different behavior), and Abstraction "
                        "(hiding implementation details)."
                    ),
                    "max_marks": 20
                },
                {
                    "question_no": 4,
                    "question": "What is the purpose of the __init__ method in Python classes?",
                    "expected_answer": (
                        "The __init__ method is a constructor that is automatically called when a new instance of "
                        "a class is created. It is used to initialize the object's attributes and set up the initial "
                        "state of the object. The 'self' parameter refers to the instance being created."
                    ),
                    "max_marks": 20
                },
            ]
        }
    },
    {
        'title': 'JavaScript: From Zero to Hero',
        'description': (
            'Master modern JavaScript — DOM manipulation, ES6+ features, '
            'async programming, fetch API, and building interactive web apps.'
        ),
        'category': 'development',
        'level': 'beginner',
        'price': 149.00,
        'thumbnail': 'course_thumbnails/system.png',
        'status': 'published',
        'videos': [
            {'title': 'JavaScript Fundamentals: Variables, Functions & DOM',
             'file': 'videos/sample_30s.mp4', 'youtube_url': 'https://www.youtube.com/watch?v=W6NZfCO5SIk', 'duration': '0:30'},
            {'title': 'ES6+, Promises, Async/Await & Fetch API',
             'file': 'videos/sample_60s.mp4', 'youtube_url': 'https://www.youtube.com/watch?v=chx9Rs41W6g', 'duration': '1:00'},
        ],
        'assignment': {
            'title': 'JavaScript Core Concepts Assignment',
            'description': (
                'Answer the assignment questions shown below and submit your '
                'responses as a PDF. Each question must follow the format:\n'
                'Q1: <question>\nAnswer: <your answer>\nQ2: ... etc.'
            ),
        },
        'exam': {
            'title': 'JavaScript Certification Exam',
            'questions': [
                {"q": "Which keyword declares a block-scoped variable in modern JavaScript?",
                 "a": "let",
                 "w": ["var", "define", "variable"]},
                {"q": "What does DOM stand for?",
                 "a": "Document Object Model",
                 "w": ["Data Object Method", "Document Oriented Module", "Dynamic Output Model"]},
                {"q": "Which method is used to select an element by its ID in JavaScript?",
                 "a": "document.getElementById()",
                 "w": ["document.querySelector()", "document.getElement()", "document.selectById()"]},
                {"q": "What is the difference between == and === in JavaScript?",
                 "a": "== checks value only; === checks both value and type",
                 "w": ["=== is slower than ==", "== is for strings, === is for numbers", "There is no difference"]},
                {"q": "What is a Promise in JavaScript?",
                 "a": "An object representing the eventual completion or failure of an asynchronous operation",
                 "w": ["A guaranteed function return value", "A type of variable declaration", "A CSS animation property"]},
                {"q": "What does the 'async' keyword do in JavaScript?",
                 "a": "It makes a function return a Promise and enables use of 'await' inside it",
                 "w": ["It makes the function run faster", "It creates a new thread", "It skips error handling"]},
                {"q": "Which method converts a JavaScript object to a JSON string?",
                 "a": "JSON.stringify()",
                 "w": ["JSON.parse()", "JSON.convert()", "JSON.encode()"]},
                {"q": "What is an arrow function in ES6?",
                 "a": "A shorter syntax for writing functions using the => operator",
                 "w": ["A function that runs only once", "A function used for DOM events only", "A built-in sorting function"]},
                {"q": "What does the fetch() API do in JavaScript?",
                 "a": "Makes HTTP requests to servers and returns a Promise",
                 "w": ["Retrieves files from the local filesystem", "Renders HTML elements", "Defines CSS styles dynamically"]},
                {"q": "What is event delegation in JavaScript?",
                 "a": "Attaching a single event listener to a parent element to manage events from child elements",
                 "w": ["Removing event listeners from DOM elements", "Creating custom HTML events", "Blocking default browser events"]},
            ],
        },
        'rubric_slug': 'javascript_from_zero_to_hero',
        'rubric': {
            "course": "JavaScript: From Zero to Hero",
            "questions": [
                {
                    "question_no": 1,
                    "question": "Explain the difference between var, let, and const in JavaScript.",
                    "expected_answer": (
                        "var is function-scoped and can be re-declared and updated. let is block-scoped, can be "
                        "updated but not re-declared. const is block-scoped and cannot be updated or re-declared "
                        "after initial assignment. Modern JavaScript prefers let and const over var to avoid "
                        "unintended hoisting and scope issues."
                    ),
                    "max_marks": 20
                },
                {
                    "question_no": 2,
                    "question": "What is a Promise in JavaScript and how does async/await relate to it?",
                    "expected_answer": (
                        "A Promise is an object that represents the eventual completion or failure of an asynchronous "
                        "operation. It has three states: pending, fulfilled, and rejected. async/await is syntactic "
                        "sugar built on top of Promises — an async function always returns a Promise, and await pauses "
                        "execution inside the function until the Promise resolves, making asynchronous code look "
                        "synchronous and easier to read."
                    ),
                    "max_marks": 20
                },
                {
                    "question_no": 3,
                    "question": "Describe DOM manipulation and give an example of how JavaScript interacts with HTML.",
                    "expected_answer": (
                        "DOM (Document Object Model) manipulation means using JavaScript to dynamically read or change "
                        "the structure, style, and content of HTML elements. For example, document.getElementById('btn') "
                        "selects an element, and element.innerHTML = 'Hello' changes its content. Event listeners like "
                        "addEventListener allow JavaScript to respond to user actions such as clicks or key presses."
                    ),
                    "max_marks": 20
                },
                {
                    "question_no": 4,
                    "question": "What is the difference between == and === in JavaScript? Why does it matter?",
                    "expected_answer": (
                        "== performs loose equality comparison and does type coercion, meaning it converts types "
                        "before comparing (e.g., 0 == '0' is true). === performs strict equality and checks both "
                        "value and type without coercion (e.g., 0 === '0' is false). Using === is considered best "
                        "practice because it avoids unexpected bugs caused by implicit type conversion."
                    ),
                    "max_marks": 20
                },
            ]
        }
    },
]

# ── Seed each course ───────────────────────────────────────────────────────────
rubric_dir = os.path.join(os.getcwd(), 'Eduvision assigment')
os.makedirs(rubric_dir, exist_ok=True)

for c_data in courses_data:
    # Create course
    course = Course.objects.create(
        title=c_data['title'],
        description=c_data['description'],
        instructor=instructor,
        category=c_data['category'],
        level=c_data['level'],
        price=c_data['price'],
        thumbnail=c_data['thumbnail'],
        status=c_data['status'],
    )
    print(f"Created Course: {course.title}")

    # Create module
    module = Module.objects.create(
        course=course,
        title="Core Concepts",
        description=f"Essential topics for {course.title}.",
        order=1,
    )

    # Create 2 videos
    for idx, v_data in enumerate(c_data['videos'], 1):
        VideoLecture.objects.create(
            module=module,
            title=v_data['title'],
            video_file=v_data.get('file'),
            youtube_url=v_data.get('youtube_url'),
            duration=v_data['duration'],
        )
        print(f"  Video {idx}: {v_data['title']}")

    # Create assignment
    Assignment.objects.create(
        module=module,
        title=c_data['assignment']['title'],
        description=c_data['assignment']['description'],
    )
    print(f"  Assignment: {c_data['assignment']['title']}")

    # Create MCQ exam
    exam = Exam.objects.create(
        course=course,
        module=module,
        title=c_data['exam']['title'],
        description=f"Test your knowledge of {course.title}.",
        duration_minutes=20,
    )
    print(f"  Exam: {exam.title}")

    for q_idx, q_data in enumerate(c_data['exam']['questions'], 1):
        q = Question.objects.create(exam=exam, text=q_data['q'], order=q_idx)
        Choice.objects.create(question=q, text=q_data['a'], is_correct=True)
        for w_text in q_data['w']:
            Choice.objects.create(question=q, text=w_text, is_correct=False)

    # Write rubric JSON for AI evaluator
    rubric_path = os.path.join(rubric_dir, f"rubric_{c_data['rubric_slug']}.json")
    with open(rubric_path, 'w', encoding='utf-8') as f:
        json.dump(c_data['rubric'], f, indent=2, ensure_ascii=False)
    print(f"  Rubric: rubric_{c_data['rubric_slug']}.json")

print("\nAll done! 2 courses seeded successfully.")
