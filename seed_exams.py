import os
import django
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eduvision.settings')
django.setup()

from courses.models import Course, Exam, Question, Choice

def seed_exams():
    # Define curated questions for specific subjects
    CURATED_DATA = {
        "python": [
            {"q": "What is the correct way to create a list in Python?", "a": "my_list = [1, 2, 3]", "w": ["my_list = (1, 2, 3)", "my_list = {1, 2, 3}", "my_list = <1, 2, 3>"]},
            {"q": "Which keyword is used to define a function in Python?", "a": "def", "w": ["func", "define", "function"]},
            {"q": "What is the purpose of the 'init' method in Python classes?", "a": "To initialize the object's attributes", "w": ["To destroy the object", "To print the object", "To copy the object"]},
            {"q": "How do you start a for loop in Python?", "a": "for x in list:", "w": ["for (x=0; x<10; x++)", "foreach x in list", "loop x in list:"]},
            {"q": "Which data type is immutable in Python?", "a": "Tuple", "w": ["List", "Dictionary", "Set"]},
            {"q": "What does PEP 8 represent?", "a": "Python's style guide", "w": ["A Python compiler", "A package manager", "A database connector"]},
            {"q": "How do you handle exceptions in Python?", "a": "try...except", "w": ["try...catch", "do...while", "if...error"]},
            {"q": "What is a lambda function?", "a": "An anonymous one-line function", "w": ["A function that calls itself", "A function with no arguments", "A function that returns a list"]},
            {"q": "Which operator is used for floor division?", "a": "//", "w": ["/", "%", "**"]},
            {"q": "What is the output of bool([])?", "a": "False", "w": ["True", "Error", "None"]}
        ],
        "javascript": [
            {"q": "Which keyword is used to declare a block-scoped variable?", "a": "let", "w": ["var", "global", "assign"]},
            {"q": "What does '===' operator do in JavaScript?", "a": "Checks for both value and type equality", "w": ["Checks for value equality only", "Assigns a value", "Checks if a variable is defined"]},
            {"q": "What is a Closure in JavaScript?", "a": "A function that remembers its outer variables", "w": ["A way to close a browser tab", "A private class method", "A method to end a loop"]},
            {"q": "Which method is used to add an element to the end of an array?", "a": "push()", "w": ["pop()", "shift()", "unshift()"]},
            {"q": "What is the purpose of 'use strict'?", "a": "To enforce stricter parsing and error handling", "w": ["To make the code run faster", "To enable ES6 features", "To allow global variables"]},
            {"q": "How do you write an arrow function?", "a": "const f = () => {}", "w": ["function f() {}", "const f = function() {}", "f => function {}"]},
            {"q": "What is the result of '2' + 2 in JavaScript?", "a": "'22'", "w": ["4", "NaN", "Error"]},
            {"q": "What is the Event Loop?", "a": "A mechanism that handles asynchronous callbacks", "w": ["A loop that repeats UI events", "A way to animate elements", "A database synchronization tool"]},
            {"q": "Which object is the top-level object in a browser environment?", "a": "window", "w": ["document", "global", "root"]},
            {"q": "What does JSON.stringify() do?", "a": "Converts a JS object to a JSON string", "w": ["Parses a JSON string", "Encrypts a string", "Validates a JSON object"]}
        ],
        "java": [
            {"q": "Which keyword is used to create a subclass in Java?", "a": "extends", "w": ["implements", "inherits", "sub"]},
            {"q": "What is the size of 'int' in Java?", "a": "32 bits", "w": ["16 bits", "64 bits", "8 bits"]},
            {"q": "Which access modifier makes a member visible only within its own class?", "a": "private", "w": ["public", "protected", "default"]},
            {"q": "What is the purpose of the 'static' keyword?", "a": "To belong to the class rather than instances", "w": ["To make a variable unchangeable", "To speed up execution", "To allow multiple threads"]},
            {"q": "Which collection allows unique elements only?", "a": "Set", "w": ["List", "Map", "Vector"]},
            {"q": "What is the superclass of all Java classes?", "a": "Object", "w": ["Class", "Base", "Root"]},
            {"q": "How do you handle errors in Java?", "a": "try-catch block", "w": ["if-error", "error-handle", "try-except"]},
            {"q": "What is the entry point of a Java application?", "a": "public static void main(String[] args)", "w": ["void start()", "public init()", "static main()"]},
            {"q": "What is an Interface?", "a": "A contract that classes must implement", "w": ["A concrete class with no methods", "A way to connect to a UI", "A type of constructor"]},
            {"q": "Which package contains basic classes like String and System?", "a": "java.lang", "w": ["java.util", "java.io", "java.net"]}
        ],
        "rust": [
            {"q": "What is the primary feature of Rust?", "a": "Memory safety without a garbage collector", "w": ["Object-oriented architecture", "Virtual machine execution", "Fast compilation speed"]},
            {"q": "Which keyword is used to declare a variable in Rust?", "a": "let", "w": ["var", "val", "def"]},
            {"q": "What is 'Ownership' in Rust?", "a": "A system to manage memory through scope", "w": ["Legal rights to the code", "A way to define classes", "A thread management tool"]},
            {"q": "How do you make a variable mutable?", "a": "let mut x = 5;", "w": ["let x = 5!", "var x = 5;", "mutable let x = 5;"]},
            {"q": "What does the 'unwrap()' method do?", "a": "Returns the value inside an Option or panics", "w": ["Converts a string to int", "Deletes a variable", "Encrypts data"]},
            {"q": "What is a 'Trait' in Rust?", "a": "A way to define shared behavior", "w": ["A type of error", "A private variable", "A loop construct"]},
            {"q": "Which tool is Rust's package manager?", "a": "Cargo", "w": ["NPM", "Pip", "Maven"]},
            {"q": "What is a 'Crate'?", "a": "A compilation unit or library", "w": ["A shipping container", "A hardware component", "A database table"]},
            {"q": "How do you write a comment in Rust?", "a": "//", "w": ["#", "--", "/*"]},
            {"q": "What is 'Pattern Matching' in Rust?", "a": "Using 'match' to branch logic", "w": ["Comparing regex strings", "Identifying file types", "A way to name variables"]}
        ],
        "go": [
            {"q": "How do you declare a variable with type inference in Go?", "a": "x := 5", "w": ["let x = 5", "var x = 5", "x = 5"]},
            {"q": "What is a 'Goroutine'?", "a": "A lightweight thread managed by Go runtime", "w": ["A recursive function", "A database query", "A type of loop"]},
            {"q": "How do you export a function from a package in Go?", "a": "Start the name with an Uppercase letter", "w": ["Use 'export' keyword", "Use 'public' keyword", "Add to exports.go"]},
            {"q": "What is the purpose of 'channels' in Go?", "a": "To communicate between goroutines", "w": ["To connect to the internet", "To store data in a list", "To handle HTTP requests"]},
            {"q": "Which data structure is used for key-value pairs in Go?", "a": "map", "w": ["dict", "hash", "object"]},
            {"q": "What is the result of 'append' function?", "a": "A new slice with the added element", "w": ["The same slice modified", "Nothing (void)", "An error code"]},
            {"q": "How do you handle errors in Go?", "a": "Functions return error as the last value", "w": ["try-catch blocks", "panic-recover only", "if-error tags"]},
            {"q": "What is a 'Slice'?", "a": "A dynamically-sized view into an array", "w": ["A piece of code", "A fixed-size array", "A type of pointer"]},
            {"q": "What does 'defer' do?", "a": "Executes a function after the current one returns", "w": ["Delays execution for 1 second", "Cancels a function", "Calls a function asynchronously"]},
            {"q": "What is the default value of an uninitialized int?", "a": "0", "w": ["nil", "null", "undefined"]}
        ]
    }

    courses = Course.objects.all()
    if not courses.exists():
        print("No courses found to seed.")
        return

    # Clear existing exams to avoid duplicates and ensure "proper" questions
    Exam.objects.all().delete()
    print("Cleared existing exams.")

    for course in courses:
        title_lower = course.title.lower()
        subject_key = "python" # default
        
        if "javascript" in title_lower or "js" in title_lower:
            subject_key = "javascript"
        elif "java" in title_lower:
            subject_key = "java"
        elif "rust" in title_lower:
            subject_key = "rust"
        elif "go" in title_lower or "golang" in title_lower:
            subject_key = "go"
        elif "python" in title_lower:
            subject_key = "python"
        
        questions_source = CURATED_DATA.get(subject_key, CURATED_DATA["python"])

        print(f"Seeding curated exam for: {course.title} (Subject: {subject_key})")
        exam = Exam.objects.create(
            course=course,
            title=f"Certification Exam: {course.title}",
            description=f"This comprehensive assessment evaluates your understanding of the core concepts covered in {course.title}.",
            duration_minutes=20
        )

        for i, q_data in enumerate(questions_source, 1):
            question = Question.objects.create(exam=exam, text=q_data["q"], order=i)
            
            # Correct answer
            Choice.objects.create(question=question, text=q_data["a"], is_correct=True)
            
            # Wrong answers
            for w_text in q_data["w"]:
                Choice.objects.create(question=question, text=w_text, is_correct=False)

    print("Curated seeding completed successfully.")

if __name__ == "__main__":
    seed_exams()
