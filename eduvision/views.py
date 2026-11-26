from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from AI.faq_bot import generate_response

def landing_page(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'landing.html')

from courses.models import Course, Enrollment, Assignment, CertificateRequest, Submission, ExamResult, SearchHistory
from courses.views import _get_recommended_courses

@login_required
def dashboard(request):
    user = request.user
    if user.is_superuser or user.role == 'admin':
        return redirect('courses:admin_dashboard')
    elif user.role == 'instructor':
        return redirect('courses:instructor_dashboard')
    else:
        # Student Dashboard
        enrollments = Enrollment.objects.filter(student=user, status='confirmed')
        enrolled_courses = [enrollment.course for enrollment in enrollments]

        # Approved certificates
        certificates = CertificateRequest.objects.filter(student=user, status='approved')

        # User submissions
        user_submissions = Submission.objects.filter(student=user).order_by('-submitted_at')[:10]

        # Recent assignments for enrolled courses
        recent_assignments = Assignment.objects.filter(
            module__course__in=enrolled_courses
        ).order_by('-created_at')[:5]

        # Exam results
        exam_results = ExamResult.objects.filter(student=user).order_by('-completed_at')[:10]

        # AI Recommendations (exclude already enrolled courses)
        enrolled_ids = [c.id for c in enrolled_courses]
        recommended_courses = _get_recommended_courses(user, exclude_ids=enrolled_ids, limit=4)

        # Persistent search history (shown after logout/login)
        search_history = list(
            SearchHistory.objects.filter(user=user).values_list('query', flat=True)[:8]
        )

        return render(request, 'courses/user_dashboard.html', {
            'enrollments': enrollments,
            'enrolled_courses': enrolled_courses,
            'recent_assignments': recent_assignments,
            'certificates': certificates,
            'user_submissions': user_submissions,
            'exam_results': exam_results,
            'recommended_courses': recommended_courses,
            'search_history': search_history,
            'user': user,
        })

@csrf_exempt
def chatbot_response(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '')
            if user_message:
                bot_message = generate_response(user_message)
                return JsonResponse({'status': 'success', 'response': bot_message})
            return JsonResponse({'status': 'error', 'message': 'No message provided'}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)
    return JsonResponse({'status': 'error', 'message': 'Invalid request method'}, status=405)
