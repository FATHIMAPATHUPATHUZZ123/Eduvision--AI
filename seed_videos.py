import os
import django
import sys

# Setup Django
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eduvision.settings')
django.setup()

from courses.models import Course, Module, VideoLecture
from django.contrib.auth import get_user_model

User = get_user_model()
instructor = User.objects.filter(role='instructor').first()

if not instructor:
    print("No instructor found. Please create a user with 'instructor' role.")
    sys.exit(1)

# Get some courses
courses = Course.objects.all()

if not courses.exists():
    print("No courses found. Run seed_programming_courses.py first.")
    sys.exit(1)

# Clear existing videos and modules to ensure clean state
print("Clearing existing video lectures and modules...")
VideoLecture.objects.all().delete()
Module.objects.all().delete()

# Define customized modules and video lectures for each course
course_specific_data = {
    'Mastering Python for Data Science': {
        'module_title': 'NumPy and Pandas for Data Science',
        'module_description': 'Mastering data structures like NumPy arrays and Pandas DataFrames for advanced data manipulation and numeric analysis.',
        'videos': [
            {'title': 'Pandas DataFrames and Series Essentials', 'file': 'videos/sample_30s.mp4', 'duration': '0:30'},
            {'title': 'NumPy Arrays and Vectorized Operations', 'file': 'videos/sample_60s.mp4', 'duration': '1:00'},
            {'title': 'Matplotlib Data Visualization Foundations', 'file': 'videos/sample_30s.mp4', 'duration': '0:45'},
        ]
    },
    'Advanced JavaScript: The Full Stack Frontier': {
        'module_title': 'Asynchronous JavaScript & Node.js Backend',
        'module_description': 'Understanding advanced asynchronous programming models, closures, execution contexts, and API development with Node.',
        'videos': [
            {'title': 'JavaScript Closures and Execution Context', 'file': 'videos/sample_30s.mp4', 'duration': '0:30'},
            {'title': 'Understanding Promises and Async Await Patterns', 'file': 'videos/sample_60s.mp4', 'duration': '1:00'},
            {'title': 'Building Robust REST APIs with Express', 'file': 'videos/sample_30s.mp4', 'duration': '0:45'},
        ]
    },
    'Rust Systems Programming: Safe & Fast': {
        'module_title': 'Rust Ownership and Systems Concurrency',
        'module_description': 'Exploring ownership, borrowing semantics, lifetimes, zero-cost abstractions, and memory safety in systems programming.',
        'videos': [
            {'title': 'Rust Ownership Borrowing and Lifetimes Explained', 'file': 'videos/sample_30s.mp4', 'duration': '0:30'},
            {'title': 'Safe Systems Concurrency with Threads and Mutexes', 'file': 'videos/sample_60s.mp4', 'duration': '1:00'},
            {'title': 'Zero Cost Abstractions and Traits Implementation', 'file': 'videos/sample_30s.mp4', 'duration': '0:45'},
        ]
    },
    'Go (Golang): The Complete Guide': {
        'module_title': 'Go Concurrency with Goroutines & Channels',
        'module_description': 'Deep dive into concurrent execution paradigms using goroutines, synchronizing with channels, and select statement architecture.',
        'videos': [
            {'title': 'Concurrent Programming with Go Goroutines', 'file': 'videos/sample_30s.mp4', 'duration': '0:30'},
            {'title': 'Synchronizing Concurrency via Channels', 'file': 'videos/sample_60s.mp4', 'duration': '1:00'},
            {'title': 'Building High Performance Concurrent Go Microservices', 'file': 'videos/sample_30s.mp4', 'duration': '0:45'},
        ]
    },
    'Java Backend Excellence with Spring Boot': {
        'module_title': 'Spring Boot REST API & Database Integration',
        'module_description': 'Enterprise architecture foundations using Spring Boot, RESTful endpoints design, and database interaction using JPA.',
        'videos': [
            {'title': 'Spring Core Dependency Injection and Autowiring', 'file': 'videos/sample_30s.mp4', 'duration': '0:30'},
            {'title': 'Connecting Databases with Spring Data JPA Hibernate', 'file': 'videos/sample_60s.mp4', 'duration': '1:00'},
            {'title': 'Securing Backend Web Services with Spring Security', 'file': 'videos/sample_30s.mp4', 'duration': '0:45'},
        ]
    }
}

for course in courses:
    data = course_specific_data.get(course.title)
    if data:
        # Create course specific module
        module = Module.objects.create(
            course=course,
            title=data['module_title'],
            description=data['module_description'],
            order=1
        )
        
        # Add course specific videos
        for vdata in data['videos']:
            video = VideoLecture.objects.create(
                module=module,
                title=vdata['title'],
                video_file=vdata['file'],
                duration=vdata['duration']
            )
            print(f"Added custom relevant video '{video.title}' to course '{course.title}'")
    else:
        # Fallback to general data if a course wasn't in our map
        module = Module.objects.create(
            course=course,
            title="Introduction & Concepts",
            description="Introduction and foundational concepts for the course.",
            order=1
        )
        video = VideoLecture.objects.create(
            module=module,
            title=f"Introduction to {course.title}",
            video_file='videos/sample_30s.mp4',
            duration='0:30'
        )
        print(f"Added generic fallback video to course '{course.title}'")

print("Video seeding completed.")
