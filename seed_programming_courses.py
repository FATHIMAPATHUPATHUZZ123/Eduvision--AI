import os
import django
import sys

# Setup Django
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eduvision.settings')
django.setup()

from courses.models import Course, Rating
from django.contrib.auth import get_user_model

User = get_user_model()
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
    print("Created instructor user 'bito123' with password 'instructor123'")
else:
    print("Using existing instructor 'bito123'")

courses_data = [
    {
        'title': 'Mastering Python for Data Science',
        'description': 'Dive deep into Python and learn how to use libraries like NumPy, Pandas, and Matplotlib for data analysis and visualization.',
        'category': 'development',
        'level': 'beginner',
        'price': 499.00,
        'thumbnail': 'course_thumbnails/python.png',
        'status': 'published'
    },
    {
        'title': 'Advanced JavaScript: The Full Stack Frontier',
        'description': 'Level up your JS skills. Master asynchronous programming, closures, and modern frameworks like React and Node.js.',
        'category': 'development',
        'level': 'intermediate',
        'price': 799.00,
        'thumbnail': 'course_thumbnails/javascript.png',
        'status': 'published'
    },
    {
        'title': 'Rust Systems Programming: Safe & Fast',
        'description': 'Learn Rust from scratch and build high-performance systems. Understand memory safety, concurrency, and zero-cost abstractions.',
        'category': 'development',
        'level': 'expert',
        'price': 1299.00,
        'thumbnail': 'course_thumbnails/system.png',
        'status': 'published'
    },
    {
        'title': 'Go (Golang): The Complete Guide',
        'description': 'Master Go programming by building real-world concurrent applications. Learn about goroutines, channels, and cloud-native patterns.',
        'category': 'development',
        'level': 'all_levels',
        'price': 0.00,
        'thumbnail': 'course_thumbnails/system.png',
        'status': 'published'
    },
    {
        'title': 'Java Backend Excellence with Spring Boot',
        'description': 'Build enterprise-grade applications with Java and Spring. Learn JPA, Security, and RESTful API design.',
        'category': 'development',
        'level': 'intermediate',
        'price': 999.00,
        'thumbnail': 'course_thumbnails/python.png',
        'status': 'published'
    }
]

for data in courses_data:
    course, created = Course.objects.update_or_create(
        title=data['title'],
        defaults={
            'instructor': instructor,
            'description': data['description'],
            'category': data['category'],
            'level': data['level'],
            'price': data['price'],
            'thumbnail': data['thumbnail'],
            'status': data['status']
        }
    )
    if created:
        print(f"Created course: {course.title}")
    else:
        print(f"Updated course: {course.title}")

    # Add some dummy ratings
    students = User.objects.filter(role='student')
    if students.exists():
        for student in students:
            Rating.objects.get_or_create(
                course=course,
                student=student,
                defaults={
                    'stars': 5 if student.username == 'Adarsh123' else 4,
                    'review': f"Amazing course on {course.title}! Highly recommended for all learners."
                }
            )

print("Seeding completed successfully.")
