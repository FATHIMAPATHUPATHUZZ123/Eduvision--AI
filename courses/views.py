from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm

import razorpay
from django.conf import settings
from accounts.models import CustomUser, Notification
from django.db.models import Avg, Count, Sum
from .models import (
    Course, CourseSubtitle, Module, Enrollment, VideoLecture, StudyMaterial,
    VideoProgress, Assignment, Submission, Exam, Question, Choice, StudentAnswer,
    Payment, CertificateRequest, Rating, ExamResult, SubtitleProgress,
    SearchHistory, StudentInterest, CourseReport
)

from .forms import (
    CourseForm, ModuleForm, VideoLectureForm, StudyMaterialForm,
    AssignmentForm, SubmissionForm, ExamForm, QuestionForm, ChoiceForm, RatingForm,
    SubtitleInlineFormSet, CourseReportForm
)

# --- Permissions ---

def is_instructor(user):
    return user.is_authenticated and (user.role == 'instructor' or user.is_superuser)

def is_student(user):
    return user.is_authenticated and (user.role == 'student' or user.is_superuser)

def is_admin(user):
    return user.is_authenticated and (user.role == 'admin' or user.is_superuser)

def log_audit_event(user, event_type, message, request=None):
    from .models import AuditLog
    ip_addr = None
    if request:
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip_addr = x_forwarded_for.split(',')[0].strip()
        else:
            ip_addr = request.META.get('REMOTE_ADDR')
    AuditLog.objects.create(
        user=user if user and user.is_authenticated else None,
        event_type=event_type,
        message=message,
        ip_address=ip_addr
    )

# --- Instructor Course Management ---

@login_required
@user_passes_test(is_instructor)
def instructor_dashboard(request):
    courses_qs = Course.objects.filter(instructor=request.user).order_by('-created_at')
    notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')
    # Fetch pending certificate requests for courses taught by this instructor
    cert_requests = CertificateRequest.objects.filter(course__instructor=request.user, status='pending').order_by('-request_date')

    # Paginate courses — 4 per page
    paginator = Paginator(courses_qs, 4)
    page_number = request.GET.get('page')
    try:
        courses = paginator.page(page_number)
    except PageNotAnInteger:
        courses = paginator.page(1)
    except EmptyPage:
        courses = paginator.page(paginator.num_pages)

    # Fetch assignment submissions for courses taught by this instructor
    submissions_qs = Submission.objects.filter(
        assignment__module__course__instructor=request.user
    ).select_related('student', 'assignment', 'assignment__module__course').order_by('-submitted_at')

    submission_status = request.GET.get('submission_status', '')
    if submission_status in ['pending', 'approved', 'rejected']:
        submissions_qs = submissions_qs.filter(status=submission_status)

    # Paginate submissions - 5 per page
    sub_paginator = Paginator(submissions_qs, 5)
    sub_page_number = request.GET.get('sub_page')
    try:
        submissions = sub_paginator.page(sub_page_number)
    except PageNotAnInteger:
        submissions = sub_paginator.page(1)
    except EmptyPage:
        submissions = sub_paginator.page(sub_paginator.num_pages)

    # Calculate Dynamic Stats
    total_enrollments = Enrollment.objects.filter(course__instructor=request.user, status='confirmed').count()
    
    avg_rating_data = Course.objects.filter(instructor=request.user).aggregate(Avg('ratings__stars'))
    avg_rating = avg_rating_data['ratings__stars__avg'] or 0.0
    
    total_earnings_data = Payment.objects.filter(course__instructor=request.user, status='success').aggregate(Sum('amount'))
    total_earnings = total_earnings_data['amount__sum'] or 0.0

    return render(request, 'courses/instructor_dashboard.html', {
        'courses': courses,
        'notifications': notifications,
        'cert_requests': cert_requests,
        'paginator': paginator,
        'total_enrollments': total_enrollments,
        'avg_rating': avg_rating,
        'total_earnings': total_earnings,
        'submissions': submissions,
        'sub_paginator': sub_paginator,
        'submission_status': submission_status,
    })

# ── Course Library ──────────────────────────────────────────────────────────
@login_required
@user_passes_test(is_instructor)
def instructor_course_library(request):
    courses_qs = Course.objects.filter(instructor=request.user).order_by('-created_at')

    # Status filter
    status_filter = request.GET.get('status', '')
    if status_filter in ['draft', 'pending', 'published']:
        courses_qs = courses_qs.filter(status=status_filter)

    # Search
    q = request.GET.get('q', '')
    if q:
        courses_qs = courses_qs.filter(title__icontains=q)

    paginator = Paginator(courses_qs, 8)
    page_number = request.GET.get('page')
    try:
        courses = paginator.page(page_number)
    except PageNotAnInteger:
        courses = paginator.page(1)
    except EmptyPage:
        courses = paginator.page(paginator.num_pages)

    return render(request, 'courses/instructor_course_library.html', {
        'courses': courses,
        'status_filter': status_filter,
        'q': q,
        'total_count': Course.objects.filter(instructor=request.user).count(),
    })


# ── My Students ─────────────────────────────────────────────────────────────
@login_required
@user_passes_test(is_instructor)
def instructor_students(request):
    enrollments = Enrollment.objects.filter(
        course__instructor=request.user,
        status='confirmed'
    ).select_related('student', 'course').order_by('-enrollment_date')

    # Course filter
    course_filter = request.GET.get('course', '')
    if course_filter:
        enrollments = enrollments.filter(course__id=course_filter)

    # Search by student name
    q = request.GET.get('q', '')
    if q:
        enrollments = enrollments.filter(student__username__icontains=q)

    my_courses = Course.objects.filter(instructor=request.user).order_by('title')

    paginator = Paginator(enrollments, 10)
    page_number = request.GET.get('page')
    try:
        enrollments = paginator.page(page_number)
    except PageNotAnInteger:
        enrollments = paginator.page(1)
    except EmptyPage:
        enrollments = paginator.page(paginator.num_pages)

    return render(request, 'courses/instructor_students.html', {
        'enrollments': enrollments,
        'my_courses': my_courses,
        'course_filter': course_filter,
        'q': q,
        'total_count': Enrollment.objects.filter(
            course__instructor=request.user, status='confirmed').count(),
    })


# ── Certificates ─────────────────────────────────────────────────────────────
@login_required
@user_passes_test(is_instructor)
def instructor_certificates(request):
    cert_requests = CertificateRequest.objects.filter(
        course__instructor=request.user
    ).select_related('student', 'course').order_by('-request_date')

    # Status filter
    status_filter = request.GET.get('status', '')
    if status_filter in ['pending', 'approved', 'rejected']:
        cert_requests = cert_requests.filter(status=status_filter)

    pending_count = CertificateRequest.objects.filter(
        course__instructor=request.user, status='pending').count()

    paginator = Paginator(cert_requests, 10)
    page_number = request.GET.get('page')
    try:
        cert_requests = paginator.page(page_number)
    except PageNotAnInteger:
        cert_requests = paginator.page(1)
    except EmptyPage:
        cert_requests = paginator.page(paginator.num_pages)

    return render(request, 'courses/instructor_certificates.html', {
        'cert_requests': cert_requests,
        'status_filter': status_filter,
        'pending_count': pending_count,
    })

@login_required
@user_passes_test(is_instructor)
def instructor_submissions(request):
    submissions_qs = Submission.objects.filter(
        assignment__module__course__instructor=request.user
    ).select_related('student', 'assignment', 'assignment__module__course').order_by('-submitted_at')

    status_filter = request.GET.get('status', '')
    if status_filter in ['pending', 'approved', 'rejected']:
        submissions_qs = submissions_qs.filter(status=status_filter)

    pending_count = Submission.objects.filter(
        assignment__module__course__instructor=request.user, status='pending').count()

    paginator = Paginator(submissions_qs, 10)
    page_number = request.GET.get('page')
    try:
        submissions = paginator.page(page_number)
    except PageNotAnInteger:
        submissions = paginator.page(1)
    except EmptyPage:
        submissions = paginator.page(paginator.num_pages)

    return render(request, 'courses/instructor_submissions.html', {
        'submissions': submissions,
        'status_filter': status_filter,
        'pending_count': pending_count,
    })

@login_required
@user_passes_test(is_instructor)
def manage_certificate_request(request, pk):
    cert_request = get_object_or_404(CertificateRequest, pk=pk, course__instructor=request.user)

    if request.method == 'POST':
        status = request.POST.get('status')
        remarks = request.POST.get('remarks', '')
        if status in ['approved', 'rejected']:
            cert_request.status = status
            cert_request.instructor_remarks = remarks
            if status == 'approved':
                import datetime
                cert_request.generated_at = datetime.datetime.now()
            cert_request.save()
            messages.success(request, f"Certificate request for {cert_request.student.username} has been {status}.")
            
            # Notify Student
            Notification.objects.create(
                user=cert_request.student,
                message=f"Your certificate request for {cert_request.course.title} has been {status}."
            )
            
    return redirect('courses:instructor_dashboard')

@login_required
@user_passes_test(is_instructor)
def course_create(request):
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES)
        subtitle_formset = SubtitleInlineFormSet(request.POST, prefix='subtitles')
        if form.is_valid() and subtitle_formset.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user
            course.save()
            subtitle_formset.instance = course
            subtitle_formset.save()
            messages.success(request, f"Course '{course.title}' created successfully!")
            return redirect('courses:instructor_dashboard')
    else:
        form = CourseForm()
        subtitle_formset = SubtitleInlineFormSet(prefix='subtitles')
    return render(request, 'courses/course_form.html', {
        'form': form,
        'subtitle_formset': subtitle_formset,
    })

@login_required
@user_passes_test(is_instructor)
def course_update(request, pk):
    course = get_object_or_404(Course, pk=pk, instructor=request.user)
    if request.method == 'POST':
        form = CourseForm(request.POST, request.FILES, instance=course)
        subtitle_formset = SubtitleInlineFormSet(request.POST, instance=course, prefix='subtitles')
        if form.is_valid() and subtitle_formset.is_valid():
            form.save()
            subtitle_formset.save()
            messages.success(request, f"Course '{course.title}' updated successfully!")
            return redirect('courses:instructor_dashboard')
    else:
        form = CourseForm(instance=course)
        subtitle_formset = SubtitleInlineFormSet(instance=course, prefix='subtitles')
    return render(request, 'courses/course_form.html', {
        'form': form,
        'subtitle_formset': subtitle_formset,
        'object': course,
        'course': course,
    })

@login_required
@user_passes_test(is_instructor)
def module_create(request, course_id):
    course = get_object_or_404(Course, pk=course_id, instructor=request.user)
    if request.method == 'POST':
        form = ModuleForm(request.POST)
        if form.is_valid():
            module = form.save(commit=False)
            module.course = course
            module.save()
            return redirect('courses:course_update', pk=course_id)
    else:
        form = ModuleForm()
    return render(request, 'courses/module_form.html', {'form': form, 'course': course})

@login_required
@user_passes_test(is_instructor)
def module_detail(request, pk):
    module = get_object_or_404(Module, pk=pk, course__instructor=request.user)
    
    exam_form = ExamForm()
    # Pre-select this module in the form
    exam_form.fields['module'].queryset = Module.objects.filter(course=module.course)
    exam_form.initial['module'] = module

    context = {
        'module': module,
        'video_form': VideoLectureForm(),
        'material_form': StudyMaterialForm(),
        'assignment_form': AssignmentForm(),
        'exam_form': exam_form,
    }
    return render(request, 'courses/module_detail.html', context)

# --- Student Views ---

def _update_student_interests(user, categories, weight_boost=1.0):
    """Helper: update StudentInterest weights for a list of categories."""
    if not user.is_authenticated:
        return
    for cat in categories:
        if not cat:
            continue
        obj, created = StudentInterest.objects.get_or_create(
            student=user, category=cat,
            defaults={'weight': weight_boost}
        )
        if not created:
            obj.weight = min(obj.weight + weight_boost * 0.5, 10.0)
            obj.save(update_fields=['weight'])


def _get_recommended_courses(user, exclude_ids=None, limit=6):
    """Return recommended courses for a student based on interests, search history, and enrollments."""
    if not user.is_authenticated or user.role != 'student':
        return Course.objects.filter(status='published').order_by('-created_at')[:limit]

    enrolled_course_ids = Enrollment.objects.filter(
        student=user, status='confirmed'
    ).values_list('course_id', flat=True)

    exclude_set = set(enrolled_course_ids)
    if exclude_ids:
        exclude_set.update(exclude_ids)

    # Gather categories of interest
    interest_categories = list(
        StudentInterest.objects.filter(student=user).order_by('-weight')
        .values_list('category', flat=True)[:5]
    )

    # Get latest search query for keyword matching
    latest_search = SearchHistory.objects.filter(user=user).order_by('-searched_at').first()
    search_query = latest_search.query if latest_search else None

    # Infer categories from enrolled courses if interests are thin
    if len(interest_categories) < 2:
        enrolled_cats = list(
            Course.objects.filter(id__in=enrolled_course_ids)
            .values_list('category', flat=True).distinct()
        )
        interest_categories = list(set(interest_categories + enrolled_cats))[:5]

    # Build queryset
    from django.db.models import Case, When, IntegerField as DjIntField, Q
    qs = Course.objects.filter(status='published').exclude(id__in=exclude_set)

    # Scoring factors
    if search_query:
        # Prioritize courses matching the latest search keyword
        qs = qs.annotate(
            search_match=Case(
                When(Q(title__icontains=search_query) | Q(description__icontains=search_query), then=0),
                default=1,
                output_field=DjIntField()
            )
        )
    else:
        qs = qs.annotate(search_match=Case(default=1, output_field=DjIntField()))

    if interest_categories:
        # Courses matching interests come next
        whens = [
            When(category=cat, then=pos)
            for pos, cat in enumerate(interest_categories)
        ]
        qs = qs.annotate(
            interest_rank=Case(*whens, default=len(interest_categories), output_field=DjIntField())
        )
    else:
        qs = qs.annotate(interest_rank=Case(default=0, output_field=DjIntField()))

    # Final ordering: Search Match (Top) -> Category Interest -> Recent
    qs = qs.order_by('search_match', 'interest_rank', '-created_at')

    return qs[:limit]


def course_catalog(request):
    courses = Course.objects.filter(status='published').annotate(
        avg_rating=Avg('ratings__stars')
    ).order_by('-created_at')

    # Filtering logic
    category = request.GET.get('category')
    level = request.GET.get('level')
    min_rating = request.GET.get('rating')
    price_type = request.GET.get('price')
    search_query = request.GET.get('q', '').strip()

    if search_query:
        courses = courses.filter(title__icontains=search_query)
        # Persist search history for authenticated users
        if request.user.is_authenticated:
            # Avoid duplicate consecutive searches
            last = SearchHistory.objects.filter(user=request.user).first()
            if not last or last.query.lower() != search_query.lower():
                SearchHistory.objects.create(user=request.user, query=search_query)
            
            # Boost categories of found courses to influence recommendations
            found_categories = list(courses.values_list('category', flat=True).distinct()[:3])
            if found_categories:
                _update_student_interests(request.user, found_categories, weight_boost=0.3)

            # Keep only last 20 searches per user
            overflow = SearchHistory.objects.filter(
                user=request.user
            ).order_by('-searched_at').values_list('id', flat=True)[20:]
            if overflow:
                SearchHistory.objects.filter(id__in=list(overflow)).delete()

    if category:
        courses = courses.filter(category=category)
        if request.user.is_authenticated:
            _update_student_interests(request.user, [category], weight_boost=0.5)
    if level:
        courses = courses.filter(level=level)
    if min_rating:
        try:
            courses = courses.filter(avg_rating__gte=float(min_rating))
        except ValueError:
            pass
    if price_type == 'free':
        courses = courses.filter(price=0)
    elif price_type == 'paid':
        courses = courses.filter(price__gt=0)

    # Context for filter sidebar
    category_counts = Course.objects.filter(status='published').values('category').annotate(count=Count('id')).order_by('category')
    levels = Course.LEVEL_CHOICES

    # Search history for this user (persisted across sessions)
    search_history = []
    if request.user.is_authenticated:
        search_history = list(
            SearchHistory.objects.filter(user=request.user).values_list('query', flat=True)[:10]
        )

    # Recommended courses
    recommended = []
    if request.user.is_authenticated and not search_query and not category:
        recommended = _get_recommended_courses(request.user, limit=4)

    context = {
        'courses': courses,
        'category_counts': category_counts,
        'levels': levels,
        'selected_category': category,
        'selected_level': level,
        'selected_rating': min_rating,
        'selected_price': price_type,
        'search_query': search_query,
        'search_history': search_history,
        'recommended_courses': recommended,
    }
    return render(request, 'courses/course_catalog.html', context)


@login_required
def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    # If not published, only instructor or admin can see it
    if course.status != 'published':
        if not (request.user == course.instructor or request.user.role == 'admin' or request.user.is_superuser):
            return redirect('courses:course_catalog')
            
    enrollment = Enrollment.objects.filter(student=request.user, course=course, status='confirmed').first()
    all_ratings = course.ratings.all().order_by('-created_at')
    
    # Rating logic
    existing_rating = course.ratings.filter(student=request.user).first()
    rating_form = RatingForm(instance=existing_rating) if existing_rating else RatingForm()
    
    return render(request, 'courses/course_detail.html', {
        'course': course, 
        'enrollment': enrollment,
        'all_ratings': all_ratings,
        'rating_form': rating_form,
        'existing_rating': existing_rating
    })

@login_required
@user_passes_test(is_student)
def enroll_course(request, pk):
    course = get_object_or_404(Course, pk=pk, status='published')
    
    # Check if already enrolled
    is_enrolled = Enrollment.objects.filter(student=request.user, course=course, status='confirmed').exists()
    if is_enrolled:
        messages.info(request, "You are already enrolled in this course.")
        return redirect('courses:classroom', pk=pk)

    if course.price > 0:
        return redirect('courses:course_payment', pk=pk)

    # Direct Enrollment (Free Course)
    Enrollment.objects.get_or_create(
        student=request.user, 
        course=course, 
        defaults={'status': 'confirmed'}
    )
    
    # Boost student interest for this course's category
    _update_student_interests(request.user, [course.category], weight_boost=2.0)
    
    # Notify Student & Instructor
    Notification.objects.create(
        user=request.user,
        message=f"You have successfully enrolled in the course: '{course.title}'."
    )
    Notification.objects.create(
        user=course.instructor,
        message=f"New student {request.user.username} has enrolled in your course: '{course.title}'."
    )
    
    messages.success(request, f"Successfully enrolled in {course.title}!")
    return redirect('courses:classroom', pk=pk)

@login_required
@user_passes_test(is_student)
def course_payment(request, pk):
    import uuid
    course = get_object_or_404(Course, pk=pk, status='published')
    
    # Check if already enrolled
    is_enrolled = Enrollment.objects.filter(student=request.user, course=course, status='confirmed').exists()
    if is_enrolled:
        messages.info(request, "You are already enrolled in this course.")
        return redirect('courses:classroom', pk=pk)

    if request.method == 'POST':
        # Simple card validation simulation
        card_name = request.POST.get('card_name', '').strip()
        card_number = request.POST.get('card_number', '').replace(' ', '').strip()
        card_expiry = request.POST.get('card_expiry', '').strip()
        card_cvv = request.POST.get('card_cvv', '').strip()

        errors = []
        if not card_name:
            errors.append("Cardholder name is required.")
        if len(card_number) < 15 or len(card_number) > 19 or not card_number.isdigit():
            errors.append("Invalid card number. Please check the digit length.")
        if '/' not in card_expiry or len(card_expiry) != 5:
            errors.append("Expiry date must be in MM/YY format.")
        if len(card_cvv) != 3 or not card_cvv.isdigit():
            errors.append("CVV must be 3 digits.")

        if errors:
            for error in errors:
                messages.error(request, error)
            return render(request, 'courses/payment_page.html', {'course': course})

        # Process payment
        payment = Payment.objects.create(
            student=request.user,
            course=course,
            razorpay_order_id=f"mock_order_{uuid.uuid4().hex[:12]}",
            razorpay_payment_id=f"mock_pay_{uuid.uuid4().hex[:12]}",
            razorpay_signature="mock_signature",
            amount=course.price,
            status='success'
        )

        enrollment, created = Enrollment.objects.get_or_create(
            student=request.user,
            course=course,
            defaults={'status': 'confirmed'}
        )
        if not created:
            enrollment.status = 'confirmed'
            enrollment.save()

        # Boost student interest for this course's category
        _update_student_interests(request.user, [course.category], weight_boost=2.0)

        # Notify Student & Instructor
        Notification.objects.create(
            user=request.user,
            message=f"Your payment was successful and you are now enrolled in: '{course.title}'."
        )
        Notification.objects.create(
            user=course.instructor,
            message=f"New student {request.user.username} has purchased and enrolled in your course: '{course.title}'."
        )

        # Log audit event
        log_audit_event(request.user, 'payment', f"Student {request.user.username} purchased course {course.title} for {course.price}", request)

        return redirect('courses:payment_success', pk=pk)

    return render(request, 'courses/payment_page.html', {'course': course})

@login_required
@user_passes_test(is_student)
def payment_success(request, pk):
    course = get_object_or_404(Course, pk=pk)
    # Check if they are actually enrolled, otherwise they shouldn't access this page
    is_enrolled = Enrollment.objects.filter(student=request.user, course=course, status='confirmed').exists()
    if not is_enrolled:
        return redirect('courses:course_detail', pk=pk)
        
    return render(request, 'courses/payment_success.html', {'course': course})

@csrf_exempt
@login_required
def payment_callback(request):
    if request.method == "POST":
        razorpay_payment_id = request.POST.get('razorpay_payment_id', '')
        razorpay_order_id = request.POST.get('razorpay_order_id', '')
        razorpay_signature = request.POST.get('razorpay_signature', '')
        
        print(f"DEBUG: Payment Callback received. Payment ID: {razorpay_payment_id}, Order ID: {razorpay_order_id}")
        
        if not all([razorpay_payment_id, razorpay_order_id, razorpay_signature]):
            messages.error(request, "Incomplete payment data received from Razorpay.")
            return redirect('courses:course_catalog')

        client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
        
        params_dict = {
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': razorpay_payment_id,
            'razorpay_signature': razorpay_signature
        }
        
        try:
            # Verify Signature
            client.utility.verify_payment_signature(params_dict)
            
            # Update Payment
            try:
                payment = Payment.objects.get(razorpay_order_id=razorpay_order_id)
            except Payment.DoesNotExist:
                print(f"DEBUG: Payment record not found for Order ID: {razorpay_order_id}")
                messages.error(request, "Payment record not found. Please contact support.")
                return redirect('courses:course_catalog')

            payment.razorpay_payment_id = razorpay_payment_id
            payment.razorpay_signature = razorpay_signature
            payment.status = 'success'
            payment.save()
            
            # Create/Update Enrollment
            enrollment, created = Enrollment.objects.get_or_create(
                student=payment.student, 
                course=payment.course,
                defaults={'status': 'confirmed'}
            )
            if not created:
                enrollment.status = 'confirmed'
                enrollment.save()
            
            # Boost student interest for this course's category
            _update_student_interests(payment.student, [payment.course.category], weight_boost=2.0)
            
            # Notify Student & Instructor
            Notification.objects.create(
                user=payment.student,
                message=f"Your payment was successful and you are now enrolled in: '{payment.course.title}'."
            )
            # Notify Instructor
            instructor = payment.course.instructor
            Notification.objects.create(
                user=instructor,
                message=f"New student {payment.student.username} has enrolled in your course: {payment.course.title}"
            )
            
            messages.success(request, f"Payment successful! You are now enrolled in {payment.course.title}")
            return redirect('courses:classroom', pk=payment.course.pk)
            
        except razorpay.errors.SignatureVerificationError as e:
            print(f"DEBUG: Signature Verification Failed: {str(e)}")
            messages.error(request, "Payment signature verification failed. Unauthorized transaction.")
            return redirect('courses:course_catalog')
        except Exception as e:
            print(f"DEBUG: Unexpected Error in Payment Callback: {str(e)}")
            messages.error(request, f"An error occurred during payment processing: {str(e)}")
            return redirect('courses:course_catalog')
            
    return redirect('courses:course_catalog')

@login_required
@user_passes_test(is_student)
def submit_rating(request, pk):
    course = get_object_or_404(Course, pk=pk)
    # Ensure they are enrolled
    if not Enrollment.objects.filter(student=request.user, course=course, status='confirmed').exists():
        messages.error(request, "You must be enrolled to rate this course.")
        return redirect('courses:course_detail', pk=pk)
    
    if request.method == 'POST':
        form = RatingForm(request.POST)
        if form.is_valid():
            rating, created = Rating.objects.update_or_create(
                course=course,
                student=request.user,
                defaults={
                    'stars': form.cleaned_data['stars'],
                    'review': form.cleaned_data['review']
                }
            )
            messages.success(request, "Thank you for your review!")
            next_url = request.POST.get('next')
            if next_url:
                return redirect(next_url)
            return redirect('courses:classroom', pk=pk)
    return redirect('courses:classroom', pk=pk)

@login_required
def classroom(request, pk):
    course = get_object_or_404(Course, pk=pk)
    
    # Check permissions
    is_instructor = (course.instructor == request.user)
    is_enrolled = Enrollment.objects.filter(student=request.user, course=course, status='confirmed').exists()
    is_admin = (request.user.role == 'admin' or request.user.is_superuser)
    
    if not (is_instructor or is_enrolled or is_admin):
        return redirect('courses:course_detail', pk=pk)

    # 1. Video Progress
    total_module_videos = VideoLecture.objects.filter(module__course=course).count()
    completed_module_videos = VideoProgress.objects.filter(student=request.user, video__module__course=course, is_completed=True).count()
    total_subtitles = course.subtitles.count()
    completed_subtitles = SubtitleProgress.objects.filter(student=request.user, subtitle__course=course, is_completed=True).count()
    
    total_videos = total_module_videos + total_subtitles
    completed_videos = completed_module_videos + completed_subtitles
    temp_is_fully_watched = (total_videos == 0 or total_videos == completed_videos)
    
    # 2. Exams & Results
    total_exams = Exam.objects.filter(course=course).count()
    exam_results = ExamResult.objects.filter(student=request.user, exam__course=course)
    passed_exam_ids = list(exam_results.filter(passed=True).values_list('exam_id', flat=True))
    taken_exam_ids = list(exam_results.values_list('exam_id', flat=True))
    course_level_exams = Exam.objects.filter(course=course, module__isnull=True)
    
    pending_exams = []
    for exam in Exam.objects.filter(course=course):
        res = exam_results.filter(exam=exam).first()
        if not res or not res.passed:
            pending_exams.append(exam)

    # all_exams_passed: student has passed all exams (question count does NOT block this —
    # an instructor can set any number of questions; what matters is whether the student passed)
    temp_all_exams_passed = (total_exams > 0 and len(pending_exams) == 0)
    
    # 3. Assignments & Submissions
    assignments = Assignment.objects.filter(module__course=course)
    total_assignments = assignments.count()

    # Ensure at least one assignment exists for the course if the student has passed exams.
    # Create a default module if the course has none (e.g. subtitle-only courses).
    if total_assignments == 0 and temp_is_fully_watched and temp_all_exams_passed:
        first_module = course.modules.first()
        if not first_module:
            first_module = Module.objects.create(
                course=course,
                title="Course Module",
                description="Auto-generated module for assignment submission."
            )
        Assignment.objects.create(
            module=first_module,
            title="Final Course Project",
            description="Please upload your final project or course-related work here for evaluation."
        )
        assignments = Assignment.objects.filter(module__course=course)
        total_assignments = assignments.count()
            
    # Check if the course has any content
    has_content = (total_videos > 0 or total_exams > 0 or total_assignments > 0)
    
    if has_content:
        is_fully_watched = temp_is_fully_watched
        # all_exams_passed is True only when: exams exist, all have 10 questions, and student passed all
        all_exams_passed = temp_all_exams_passed
    else:
        is_fully_watched = False
        all_exams_passed = False
    
    approved_submissions_count = Submission.objects.filter(
        student=request.user, 
        assignment__module__course=course, 
        status='approved'
    ).count()
    
    pending_assignments = []
    for assignment in assignments:
        sub = Submission.objects.filter(student=request.user, assignment=assignment).first()
        if not sub or sub.status != 'approved':
            pending_assignments.append(assignment)
            
    all_assignments_approved = (total_assignments == 0 or total_assignments == approved_submissions_count)
    
    # cert_eligible: must have videos, must have passed exams (exams are required), must have approved assignment
    if has_content and total_videos > 0 and total_exams > 0:
        cert_eligible = is_fully_watched and all_exams_passed and (all_assignments_approved)
    else:
        cert_eligible = False

    completed_subtitle_ids = list(SubtitleProgress.objects.filter(
        student=request.user, subtitle__course=course, is_completed=True
    ).values_list('subtitle_id', flat=True))
    
    # 4. Context Preparation
    context = {
        'course': course,
        'is_instructor_view': is_instructor,
        'is_enrolled': is_enrolled,
        'is_fully_watched': is_fully_watched,
        'total_videos': total_videos,
        'completed_videos': completed_videos,
        'total_exams': total_exams,
        'passed_exams_count': len(passed_exam_ids),
        'pending_exams': pending_exams,
        'all_exams_passed': all_exams_passed,
        'passed_exam_ids': passed_exam_ids,
        'taken_exam_ids': taken_exam_ids,
        'course_level_exams': course_level_exams,
        'total_assignments': total_assignments,
        'pending_assignments': pending_assignments,
        'approved_submissions_count': approved_submissions_count,
        'all_assignments_approved': all_assignments_approved,
        'cert_eligible': cert_eligible,
        'cert_request': CertificateRequest.objects.filter(student=request.user, course=course).first(),
        'completed_subtitle_ids': completed_subtitle_ids,
    }
    
    # Active Content logic
    video_id = request.GET.get('video')
    assignment_id = request.GET.get('assignment')
    exam_id = request.GET.get('exam')
    subtitle_id = request.GET.get('subtitle')
    
    if video_id:
        context['active_video'] = get_object_or_404(VideoLecture, pk=video_id, module__course=course)
        context['progress'], _ = VideoProgress.objects.get_or_create(student=request.user, video=context['active_video'])
    elif subtitle_id:
        context['active_subtitle'] = get_object_or_404(CourseSubtitle, pk=subtitle_id, course=course)
        context['subtitle_progress'], _ = SubtitleProgress.objects.get_or_create(student=request.user, subtitle=context['active_subtitle'])
    elif assignment_id:
        if all_exams_passed:
            context['active_assignment'] = get_object_or_404(Assignment, pk=assignment_id, module__course=course)
            context['submission'] = Submission.objects.filter(student=request.user, assignment=context['active_assignment']).first()
            context['submission_form'] = SubmissionForm()
            # Load rubric questions so students can see what to answer before submitting
            try:
                import json as _json
                import os as _os
                course_title_slug = course.title.lower().replace(' ', '_').replace(':', '').replace('(', '').replace(')', '')
                _rubric_path = _os.path.join(settings.BASE_DIR, 'Eduvision assigment', f'rubric_{course_title_slug}.json')
                if not _os.path.exists(_rubric_path):
                    _rubric_path = _os.path.join(settings.BASE_DIR, 'Eduvision assigment', 'rubric.json')
                with open(_rubric_path, 'r', encoding='utf-8') as _f:
                    _rubric_data = _json.load(_f)
                context['rubric_questions'] = _rubric_data.get('questions', [])
            except Exception:
                context['rubric_questions'] = []
        else:
            messages.error(request, "You must pass all examinations before accessing assignments.")
            return redirect('courses:classroom', pk=course.pk)
    elif exam_id:
        if is_fully_watched:
            context['active_exam'] = get_object_or_404(Exam, pk=exam_id, course=course)
            context['exam_result'] = ExamResult.objects.filter(student=request.user, exam=context['active_exam']).first()
        else:
            messages.error(request, "You must watch all videos before accessing exams.")
            return redirect('courses:classroom', pk=course.pk)

    # Default active item if nothing is selected and course has no modules but has subtitles
    if not (video_id or assignment_id or exam_id or subtitle_id):
        first_module = course.modules.first()
        if first_module:
            first_video = first_module.video_lectures.first()
            if first_video:
                context['active_video'] = first_video
                context['progress'], _ = VideoProgress.objects.get_or_create(student=request.user, video=first_video)
        else:
            first_subtitle = course.subtitles.first()
            if first_subtitle:
                context['active_subtitle'] = first_subtitle
                context['subtitle_progress'], _ = SubtitleProgress.objects.get_or_create(student=request.user, subtitle=first_subtitle)
    
    return render(request, 'courses/classroom.html', context)

@login_required
@user_passes_test(is_student)
def request_certificate(request, pk):
    if not request.user.first_name or not request.user.last_name:
        messages.warning(request, "Please update your First Name and Last Name in your profile before requesting a certificate.")
        return redirect('accounts:profile')

    course = get_object_or_404(Course, pk=pk)
    
    # Ensure course has content
    total_module_videos = VideoLecture.objects.filter(module__course=course).count()
    total_subtitles = course.subtitles.count()
    total_videos = total_module_videos + total_subtitles
    total_exams = Exam.objects.filter(course=course).count()
    total_assignments = Assignment.objects.filter(module__course=course).count()
    if total_videos == 0 and total_exams == 0 and total_assignments == 0:
        messages.error(request, "This course has no content yet, so you cannot request a certificate.")
        return redirect('courses:classroom', pk=pk)
    
    # 1. Verify Video Completion
    completed_module_videos = VideoProgress.objects.filter(student=request.user, video__module__course=course, is_completed=True).count()
    completed_subtitles = SubtitleProgress.objects.filter(student=request.user, subtitle__course=course, is_completed=True).count()
    completed_videos = completed_module_videos + completed_subtitles
    if total_videos > 0 and completed_videos < total_videos:
        messages.error(request, "You must complete all videos first.")
        return redirect('courses:classroom', pk=pk)

    # 2. Verify Exam Completion
    exam_results = ExamResult.objects.filter(student=request.user, exam__course=course)
    if total_exams > 0:
        passed_exams_count = exam_results.filter(passed=True).count()
        if passed_exams_count < total_exams:
            messages.error(request, "You must pass all exams with a score of 50% or above first.")
            return redirect('courses:classroom', pk=pk)

    # 3. Verify Assignment Approval
    approved_submissions = Submission.objects.filter(student=request.user, assignment__module__course=course, status='approved').count()
    if total_assignments > 0 and approved_submissions < total_assignments:
        messages.error(request, "All assignments must be approved by the instructor before requesting a certificate.")
        return redirect('courses:classroom', pk=pk)
    
    cert_request, created = CertificateRequest.objects.get_or_create(student=request.user, course=course)
    if created:
        messages.success(request, "Certificate request submitted successfully!")
        # Notify Instructor
        Notification.objects.create(
            user=course.instructor,
            message=f"Student {request.user.username} has requested a certificate for {course.title}"
        )
    else:
        messages.info(request, "You have already requested a certificate for this course.")
        
    return redirect('courses:classroom', pk=pk)

# --- Instructor Content Management ---

@login_required
@user_passes_test(is_instructor)
def video_lecture_create(request, module_id):
    module = get_object_or_404(Module, pk=module_id, course__instructor=request.user)
    if request.method == 'POST':
        form = VideoLectureForm(request.POST, request.FILES, module=module)
        if form.is_valid():
            video = form.save(commit=False)
            video.module = module
            video.save()
            messages.success(request, f"Successfully uploaded video '{video.title}'!")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error if field == '__all__' else f"Error in {field}: {error}")
    return redirect('courses:module_detail', pk=module_id)

@login_required
@user_passes_test(is_instructor)
def study_material_create(request, module_id):
    module = get_object_or_404(Module, pk=module_id, course__instructor=request.user)
    if request.method == 'POST':
        form = StudyMaterialForm(request.POST, request.FILES)
        if form.is_valid():
            material = form.save(commit=False)
            material.module = module
            material.save()
            messages.success(request, f"Successfully uploaded study material '{material.title}'!")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error if field == '__all__' else f"Error in {field}: {error}")
    return redirect('courses:module_detail', pk=module_id)

@login_required
@user_passes_test(is_instructor)
def assignment_create(request, module_id):
    module = get_object_or_404(Module, pk=module_id, course__instructor=request.user)
    if request.method == 'POST':
        form = AssignmentForm(request.POST)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.module = module
            assignment.save()
            messages.success(request, f"Successfully created assignment '{assignment.title}'!")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error if field == '__all__' else f"Error in {field}: {error}")
    return redirect('courses:module_detail', pk=module_id)

# --- Video Progress Tracking ---

@csrf_exempt
@login_required
def video_progress_update(request, video_id):
    """Mark a video lecture as completed. Only actual students can track progress."""
    if request.method == 'POST':
        # Allow only students to track progress (instructors are just previewing)
        if not (request.user.role == 'student' or request.user.is_superuser):
            return JsonResponse({'status': 'skipped', 'reason': 'not_student'}, status=200)
        video = get_object_or_404(VideoLecture, pk=video_id)
        progress, created = VideoProgress.objects.get_or_create(student=request.user, video=video)
        progress.is_completed = True
        progress.save()
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'failed'}, status=400)

@csrf_exempt
@login_required
def subtitle_progress_update(request, subtitle_id):
    """Mark a course subtitle/topic as completed. Only actual students can track progress."""
    if request.method == 'POST':
        # Allow only students to track progress (instructors are just previewing)
        if not (request.user.role == 'student' or request.user.is_superuser):
            return JsonResponse({'status': 'skipped', 'reason': 'not_student'}, status=200)
        subtitle = get_object_or_404(CourseSubtitle, pk=subtitle_id)
        progress, created = SubtitleProgress.objects.get_or_create(student=request.user, subtitle=subtitle)
        progress.is_completed = True
        progress.save()
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'failed'}, status=400)

# --- Assignments & Exams ---

_ai_evaluator = None

def get_ai_evaluator():
    global _ai_evaluator
    if _ai_evaluator is None:
        from AI.ai_evaluator import AIEvaluationSystem
        _ai_evaluator = AIEvaluationSystem()
    return _ai_evaluator

def extract_answers_from_pdf(pdf_path):
    """Parse a student PDF and return a dict of {question_no (int): answer_text}.
    
    Expected format in PDF:
        Q1: <question text>
        Answer: <student answer>
        
        Q2: <question text>
        Answer: <student answer>
    """
    import PyPDF2
    import re
    answers = {}
    try:
        reader = PyPDF2.PdfReader(pdf_path)
        text = ""
        for page in reader.pages:
            text_extracted = page.extract_text()
            if text_extracted:
                text += text_extracted + "\n"
        # Match Q<N>: (question text) Answer: (answer text)
        matches = re.findall(
            r'Q(\d+):\s*[\s\S]*?Answer:\s*([\s\S]*?)(?=Q\d+:|$)',
            text,
            re.IGNORECASE
        )
        for q_no_str, ans_text in matches:
            try:
                q_no = int(q_no_str)
                answers[q_no] = ans_text.strip()
            except ValueError:
                pass
    except Exception as e:
        print(f"Error parsing PDF: {e}")
    return answers

@login_required
@user_passes_test(is_student)
def assignment_submission(request, assignment_id):
    assignment = get_object_or_404(Assignment, pk=assignment_id)
    course = assignment.module.course
    
    # Prerequisite Check
    total_module_videos = VideoLecture.objects.filter(module__course=course).count()
    completed_module_videos = VideoProgress.objects.filter(student=request.user, video__module__course=course, is_completed=True).count()
    total_subtitles = course.subtitles.count()
    completed_subtitles = SubtitleProgress.objects.filter(student=request.user, subtitle__course=course, is_completed=True).count()
    
    total_videos = total_module_videos + total_subtitles
    completed_videos = completed_module_videos + completed_subtitles
    is_fully_watched = (total_videos == 0 or total_videos == completed_videos)
    
    total_exams = Exam.objects.filter(course=course).count()
    # Find exams not passed by the current student
    all_exams = Exam.objects.filter(course=course)
    pending_exams_count = 0
    for exam in all_exams:
        result = ExamResult.objects.filter(student=request.user, exam=exam).first()
        if not result or not result.passed:
            pending_exams_count += 1
    
    all_exams_passed = (total_exams == 0 or pending_exams_count == 0)
    
    if not is_fully_watched:
        messages.error(request, "You must watch all videos before submitting assignments.")
        return redirect(f"{reverse('courses:classroom', kwargs={'pk': course.pk})}?assignment={assignment.id}")
    
    if not all_exams_passed:
        messages.error(request, "You must pass all examinations before submitting assignments.")
        return redirect(f"{reverse('courses:classroom', kwargs={'pk': course.pk})}?assignment={assignment.id}")

    if request.method == 'POST':
        form = SubmissionForm(request.POST, request.FILES)
        if form.is_valid():
            # Check if already submitted
            Submission.objects.filter(student=request.user, assignment=assignment).delete()
            
            submission = form.save(commit=False)
            submission.student = request.user
            submission.assignment = assignment
            submission.save()
            
            # ── AI Assignment Evaluation (uses AI/ai_evaluator.py) ──────────
            try:
                import json
                import os
                
                # 1. Parse student PDF: returns {q_no (int): answer_text}
                student_answers_dict = extract_answers_from_pdf(submission.file.path)
                
                # 2. Load the course-specific rubric (falls back to default rubric.json)
                course_title_slug = course.title.lower().replace(' ', '_').replace(':', '').replace('(', '').replace(')', '')
                rubric_path = os.path.join(settings.BASE_DIR, 'Eduvision assigment', f'rubric_{course_title_slug}.json')
                if not os.path.exists(rubric_path):
                    rubric_path = os.path.join(settings.BASE_DIR, 'Eduvision assigment', 'rubric.json')
                with open(rubric_path, 'r', encoding='utf-8') as f:
                    rubric_data = json.load(f)
                rubric_questions = rubric_data.get("questions", [])
                
                # 3. Build the assignment_data payload for AIEvaluationSystem
                #    Match student answers by Q-number extracted from PDF
                assignment_data = {"questions": []}
                for idx, q in enumerate(rubric_questions, start=1):
                    q_no = q.get("question_no", idx)
                    # Prefer exact Q-number match from PDF; fall back to positional index
                    student_ans = student_answers_dict.get(q_no) or student_answers_dict.get(idx, "")
                    assignment_data["questions"].append({
                        "question_no": q_no,
                        "question": q["question"],
                        "expected_answer": q["expected_answer"],
                        "student_answer": student_ans,
                        "max_marks": q["max_marks"]
                    })
                
                # 4. Run the AI evaluator (AI/ai_evaluator.py :: AIEvaluationSystem)
                evaluator = get_ai_evaluator()
                report_json = evaluator.evaluate_assignment(assignment_data)
                report = json.loads(report_json)
                
                # 5. Extract overall score and feedback from report
                raw_percentage = report.get("percentage", "0%")
                percentage = float(str(raw_percentage).replace("%", "").strip())
                marks_obtained = report.get("marks_obtained", 0.0)
                total_marks = report.get("total_marks", 80.0)
                overall_feedback = report.get("overall_feedback", "")
                
                # 6. Build human-readable feedback report
                feedback_parts = [
                    "--- AI AUTO-EVALUATION REPORT ---",
                    f"Status: Evaluated successfully",
                    f"Overall Marks: {marks_obtained}/{total_marks} ({percentage}%)",
                    f"Overall Feedback: {overall_feedback}",
                    "",
                    "Question-Wise Breakdown:"
                ]
                
                any_plagiarism = False
                for q_eval in report.get("question_wise_evaluation", []):
                    q_no = q_eval["question_no"]
                    feedback_parts.append(
                        f"Q{q_no}: Marks: {q_eval['marks_awarded']} - {q_eval['feedback']}"
                    )
                    if q_eval.get("plagiarism_detected", False):
                        any_plagiarism = True
                
                # 7. Save grade and feedback to submission
                submission.grade = percentage
                submission.feedback = "\n".join(feedback_parts)
                
                # 8. Set approval status based on AI result
                if any_plagiarism:
                    submission.status = 'pending'
                    messages.warning(
                        request,
                        "Assignment submitted. Plagiarism was detected in some answers; "
                        "the submission is pending manual review by the instructor."
                    )
                elif percentage >= 50.0:
                    submission.status = 'approved'
                    messages.success(
                        request,
                        f"Assignment submitted and AI-evaluated! Grade: {percentage:.1f}%. Status: Approved ✅"
                    )
                else:
                    submission.status = 'rejected'
                    messages.warning(
                        request,
                        f"Assignment evaluated but score too low: {percentage:.1f}% (passing: 50%). Status: Rejected."
                    )
                
                submission.save()
                
                # 9. Notify student
                Notification.objects.create(
                    user=request.user,
                    message=(
                        f"AI Evaluated: Your submission for '{assignment.title}' in '{course.title}' "
                        f"was graded: {percentage:.1f}%. Status: {submission.get_status_display()}."
                    )
                )
                
            except Exception as e:
                import traceback
                print(f"[AI Evaluation Error] {e}")
                traceback.print_exc()
                # Fallback: leave as pending for manual instructor review
                submission.status = 'pending'
                submission.save()
                messages.warning(
                    request,
                    "Assignment submitted successfully, but AI auto-evaluation encountered an error. "
                    "It will be reviewed manually by the instructor."
                )
            
            # Notify Instructor
            Notification.objects.create(
                user=course.instructor,
                message=f"Student {request.user.username} has submitted assignment '{assignment.title}' for '{course.title}'."
            )
            
            return redirect(f"{reverse('courses:classroom', kwargs={'pk': course.pk})}?assignment={assignment.id}")
        else:
            messages.error(request, f"Submission failed: {form.errors}")
            return redirect(f"{reverse('courses:classroom', kwargs={'pk': course.pk})}?assignment={assignment.id}")
            
    return redirect(f"{reverse('courses:classroom', kwargs={'pk': course.pk})}?assignment={assignment.id}")

@login_required
@user_passes_test(is_instructor)
def submission_list(request, assignment_id):
    assignment = get_object_or_404(Assignment, pk=assignment_id, module__course__instructor=request.user)
    submissions = Submission.objects.filter(assignment=assignment).order_by('-submitted_at')
    return render(request, 'courses/submission_list.html', {
        'submissions': submissions,
        'assignment': assignment
    })

@login_required
@user_passes_test(is_instructor)
def grade_submission(request, pk):
    submission = get_object_or_404(Submission, pk=pk, assignment__module__course__instructor=request.user)
    next_url = request.POST.get('next') or request.GET.get('next', '')
    if request.method == 'POST':
        submission.grade = request.POST.get('grade')
        submission.feedback = request.POST.get('feedback')
        submission.status = request.POST.get('status', 'approved')  # Default to approved if graded
        submission.save()
        
        # Notify Student
        Notification.objects.create(
            user=submission.student,
            message=f"Your submission for assignment '{submission.assignment.title}' in '{submission.assignment.module.course.title}' has been graded. Status: {submission.status.capitalize()} (Grade: {submission.grade or 'N/A'})."
        )
        
        messages.success(request, f"Submission for {submission.student.username} graded and {submission.status}!")
        if next_url:
            return redirect(next_url)
        return redirect('courses:submission_list', assignment_id=submission.assignment.pk)
    return render(request, 'courses/grade_form.html', {'submission': submission, 'next_url': next_url})

# --- Examination Logic ---

@login_required
@user_passes_test(is_instructor)
def exam_create(request, course_id):
    course = get_object_or_404(Course, pk=course_id, instructor=request.user)
    if request.method == 'POST':
        form = ExamForm(request.POST)
        if form.is_valid():
            exam = form.save(commit=False)
            exam.course = course
            exam.module = None  # Course-level exam (not tied to a module)
            exam.save()
            messages.success(request, f"MCQ Exam '{exam.title}' created! Now add 10 questions to it.")
            return redirect('courses:exam_detail', pk=exam.pk)
    else:
        form = ExamForm()
        
    return render(request, 'courses/exam_form.html', {
        'form': form, 
        'course': course
    })

@login_required
@user_passes_test(is_instructor)
def question_create(request, exam_id):
    exam = get_object_or_404(Exam, pk=exam_id, course__instructor=request.user)
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.exam = exam
            question.save()
            messages.success(request, "Successfully added question to exam!")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error if field == '__all__' else f"Error in {field}: {error}")
    return redirect('courses:exam_detail', pk=exam_id)

@login_required
@user_passes_test(is_instructor)
def exam_detail(request, pk):
    exam = get_object_or_404(Exam, pk=pk, course__instructor=request.user)
    q_count = exam.questions.count()
    questions_needed = max(0, 10 - q_count)
    next_question_number = q_count + 1
    context = {
        'exam': exam,
        'question_form': QuestionForm(),
        'choice_form': ChoiceForm(),
        'q_count': q_count,
        'questions_needed': questions_needed,
        'next_question_number': next_question_number,
    }
    return render(request, 'courses/exam_detail.html', context)

@login_required
@user_passes_test(is_instructor)
def choice_create(request, question_id):
    question = get_object_or_404(Question, pk=question_id, exam__course__instructor=request.user)
    if request.method == 'POST':
        form = ChoiceForm(request.POST)
        if form.is_valid():
            choice = form.save(commit=False)
            choice.question = question
            choice.save()
            messages.success(request, "Successfully added choice to question!")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error if field == '__all__' else f"Error in {field}: {error}")
    return redirect('courses:exam_detail', pk=question.exam.pk)

@login_required
@user_passes_test(is_instructor)
def question_edit(request, question_id):
    question = get_object_or_404(Question, pk=question_id, exam__course__instructor=request.user)
    if request.method == 'POST':
        form = QuestionForm(request.POST, instance=question)
        if form.is_valid():
            form.save()
            messages.success(request, "Question updated successfully!")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error if field == '__all__' else f"Error in {field}: {error}")
    return redirect('courses:exam_detail', pk=question.exam.pk)

@login_required
@user_passes_test(is_instructor)
def question_delete(request, question_id):
    question = get_object_or_404(Question, pk=question_id, exam__course__instructor=request.user)
    exam_pk = question.exam.pk
    if request.method == 'POST':
        question.delete()
        messages.success(request, "Question deleted successfully!")
    return redirect('courses:exam_detail', pk=exam_pk)

@login_required
@user_passes_test(is_instructor)
def choice_edit(request, choice_id):
    choice = get_object_or_404(Choice, pk=choice_id, question__exam__course__instructor=request.user)
    if request.method == 'POST':
        form = ChoiceForm(request.POST, instance=choice)
        if form.is_valid():
            form.save()
            messages.success(request, "Choice updated successfully!")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error if field == '__all__' else f"Error in {field}: {error}")
    return redirect('courses:exam_detail', pk=choice.question.exam.pk)

@login_required
@user_passes_test(is_instructor)
def choice_delete(request, choice_id):
    choice = get_object_or_404(Choice, pk=choice_id, question__exam__course__instructor=request.user)
    exam_pk = choice.question.exam.pk
    if request.method == 'POST':
        choice.delete()
        messages.success(request, "Choice deleted successfully!")
    return redirect('courses:exam_detail', pk=exam_pk)

@login_required
@user_passes_test(is_student)
def exam_take(request, pk):
    exam = get_object_or_404(Exam, pk=pk)
    # Check if student is enrolled
    if not Enrollment.objects.filter(student=request.user, course=exam.course, status='confirmed').exists():
        messages.error(request, "You must be enrolled in the course to take this exam.")
        return redirect('courses:course_detail', pk=exam.course.pk)

    # Check if all videos are watched
    course = exam.course
    total_module_videos = VideoLecture.objects.filter(module__course=course).count()
    completed_module_videos = VideoProgress.objects.filter(student=request.user, video__module__course=course, is_completed=True).count()
    total_subtitles = course.subtitles.count()
    completed_subtitles = SubtitleProgress.objects.filter(student=request.user, subtitle__course=course, is_completed=True).count()
    
    total_videos = total_module_videos + total_subtitles
    completed_videos = completed_module_videos + completed_subtitles
    is_fully_watched = (total_videos == 0 or total_videos == completed_videos)
    
    if not is_fully_watched:
        messages.error(request, "You must complete all videos before taking the exam.")
        return redirect('courses:classroom', pk=course.pk)

    if request.method == 'POST':
        score = 0  # number of correct answers
        questions = exam.questions.all()
        total = questions.count()
        
        for question in questions:
            choice_id = request.POST.get(f'question_{question.id}')
            if choice_id:
                choice = get_object_or_404(Choice, pk=choice_id)
                StudentAnswer.objects.update_or_create(
                    student=request.user,
                    exam=exam,
                    question=question,
                    defaults={'selected_choice': choice}
                )
                if choice.is_correct:
                    score += 1
        
        # MCQ Scoring: 2 marks per correct answer
        marks_per_question = 2
        marks_obtained = score * marks_per_question
        total_marks = total * marks_per_question
        percentage = (score / total * 100) if total > 0 else 0
        # Pass condition: marks_obtained >= 10 (i.e., ≥5 correct out of 10 = 50%)
        passed = marks_obtained >= 10
        
        # Save or update exam result
        result, created = ExamResult.objects.update_or_create(
            student=request.user,
            exam=exam,
            defaults={
                'score': score,
                'total_questions': total,
                'marks_obtained': marks_obtained,
                'total_marks': total_marks,
                'percentage': percentage,
                'passed': passed
            }
        )
        
        return render(request, 'courses/exam_result.html', {
            'exam': exam,
            'result': result,
        })
    
    # If already taken, allow retake
    existing_result = ExamResult.objects.filter(student=request.user, exam=exam).first()
    
    return render(request, 'courses/exam_take.html', {
        'exam': exam,
        'existing_result': existing_result
    })

# --- Admin Views ---

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    pending_courses = Course.objects.filter(status='pending').order_by('-created_at')[:5]
    total_courses = Course.objects.count()
    total_enrollments = Enrollment.objects.count()
    pending_count = Course.objects.filter(status='pending').count()
    total_users = CustomUser.objects.count()
    total_instructors = CustomUser.objects.filter(role='instructor').count()
    total_students = CustomUser.objects.filter(role='student').count()
    
    # Accurate Analytics from Database
    total_revenue_data = Payment.objects.filter(status='success').aggregate(Sum('amount'))
    revenue = total_revenue_data['amount__sum'] or 0.0
    growth_rate = "+12.5%"
    active_now = 42
    
    # System health stats (Telemetry widgets)
    import sys
    import platform
    import os
    db_size_bytes = 0
    if os.path.exists('db.sqlite3'):
        db_size_bytes = os.path.getsize('db.sqlite3')
    db_size_mb = round(db_size_bytes / (1024 * 1024), 2)
    
    # We can inject simulated dynamic health metrics
    import time
    cpu_percent = 25 + int(30 * (time.time() % 3) / 3) # fluctuates between 25% and 55%
    mem_percent = 62
    disk_percent = 48
    
    system_metrics = {
        'cpu': cpu_percent,
        'mem': mem_percent,
        'disk': disk_percent,
        'db_size': db_size_mb,
        'python_version': platform.python_version(),
        'django_version': '5.0.3',
    }

    # Fetch dynamic recent activities / logs
    from .models import AuditLog, Complaint
    recent_logs = AuditLog.objects.select_related('user').order_by('-created_at')[:5]
    pending_complaints_count = Complaint.objects.filter(status='pending').count()
    pending_course_reports_count = CourseReport.objects.filter(status='pending').count()
    
    recent_activities = []
    for log in recent_logs:
        recent_activities.append({
            'type': log.event_type,
            'msg': log.message,
            'time': log.created_at,
        })
    
    # Add manual fallbacks if empty
    if not recent_activities:
        recent_activities = [
            {'type': 'security', 'msg': 'System initialized with secure logs', 'time': request.user.date_joined},
        ]

    context = {
        'pending_courses': pending_courses,
        'total_courses': total_courses,
        'total_enrollments': total_enrollments,
        'pending_count': pending_count,
        'total_users': total_users,
        'total_instructors': total_instructors,
        'total_students': total_students,
        'revenue': revenue,
        'growth_rate': growth_rate,
        'active_now': active_now,
        'recent_activities': recent_activities,
        'system_metrics': system_metrics,
        'pending_complaints_count': pending_complaints_count,
        'pending_course_reports_count': pending_course_reports_count,
    }
    return render(request, 'courses/admin_dashboard.html', context)

@login_required
@user_passes_test(is_admin)
def admin_course_list(request):
    qs = Course.objects.all().order_by('-created_at')
    status_filter = request.GET.get('status')
    if status_filter in ['draft', 'pending', 'published']:
        qs = qs.filter(status=status_filter)
    return render(request, 'courses/admin_course_list.html', {'courses': qs})

@login_required
@user_passes_test(is_admin)
def admin_course_approval(request, pk):
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        old_status = course.status
        new_status = request.POST.get('status')
        course.status = new_status
        course.save()
        log_audit_event(
            request.user, 
            'course', 
            f"Updated course status for '{course.title}' from {old_status} to {new_status}", 
            request
        )
        messages.success(request, f"Course status updated to {course.get_status_display()}")
        return redirect('courses:admin_dashboard')
    return render(request, 'courses/admin_course_review.html', {'course': course})

def admin_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            log_audit_event(user, 'login', f"Admin user {user.username} authenticated successfully", request)
            return redirect('courses:admin_dashboard')
        else:
            log_audit_event(None, 'failed_login', "Failed admin authentication attempt", request)
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/admin_login.html', {'form': form})

@login_required
@user_passes_test(is_admin)
def admin_user_list(request):
    qs = CustomUser.objects.all().order_by('-date_joined')
    search_query = request.GET.get('search', '')
    if search_query:
        qs = qs.filter(username__icontains=search_query) | qs.filter(email__icontains=search_query)
    
    role_filter = request.GET.get('role')
    if role_filter in ['student', 'instructor', 'admin']:
        qs = qs.filter(role=role_filter)
    
    active_role = request.GET.get('role', 'all')
    return render(request, 'courses/admin_user_list.html', {
        'users': qs, 
        'active_role': active_role,
        'search_query': search_query
    })

@login_required
@user_passes_test(is_admin)
def admin_user_toggle_staff(request, pk):
    if request.method == 'POST':
        user = get_object_or_404(CustomUser, pk=pk)
        user.is_staff = not user.is_staff
        user.save()
        log_audit_event(request.user, 'user_op', f"Toggled is_staff status for {user.username} to {user.is_staff}", request)
        messages.success(request, f"Staff status for {user.username} updated.")
    return redirect('courses:admin_user_list')

@login_required
@user_passes_test(is_admin)
def admin_user_manage(request, pk):
    if request.method == 'POST':
        user = get_object_or_404(CustomUser, pk=pk)
        action = request.POST.get('action')
        if action == 'toggle_active':
            user.is_active = not user.is_active
            user.save()
            log_audit_event(request.user, 'user_op', f"Toggled active status for {user.username} to {user.is_active}", request)
            messages.success(request, f"User {user.username} active status set to {user.is_active}")
        elif action == 'change_role':
            new_role = request.POST.get('role')
            if new_role in ['student', 'instructor', 'admin']:
                old_role = user.role
                user.role = new_role
                user.save()
                log_audit_event(request.user, 'user_op', f"Changed role of {user.username} from {old_role} to {new_role}", request)
                messages.success(request, f"Role for {user.username} updated to {user.get_role_display()}")
        elif action == 'delete':
            username = user.username
            user.delete()
            log_audit_event(request.user, 'security', f"Deleted user account: {username}", request)
            messages.warning(request, f"User account '{username}' was permanently deleted.")
    return redirect('courses:admin_user_list')

@login_required
@user_passes_test(is_admin)
def admin_enrollment_list(request):
    qs = Enrollment.objects.all().select_related('student', 'course').order_by('-enrollment_date')
    search_query = request.GET.get('search', '')
    if search_query:
        qs = qs.filter(student__username__icontains=search_query) | qs.filter(course__title__icontains=search_query)
    
    status_filter = request.GET.get('status')
    if status_filter in ['confirmed', 'pending_payment', 'requested', 'rejected']:
        qs = qs.filter(status=status_filter)
        
    return render(request, 'courses/admin_enrollment_list.html', {
        'enrollments': qs,
        'search_query': search_query,
        'active_status': status_filter or 'all'
    })

@login_required
@user_passes_test(is_admin)
def admin_enrollment_manage(request, pk):
    if request.method == 'POST':
        enrollment = get_object_or_404(Enrollment, pk=pk)
        action = request.POST.get('action')
        if action == 'confirm':
            enrollment.status = 'confirmed'
            enrollment.save()
            
            # Notify Student
            Notification.objects.create(
                user=enrollment.student,
                message=f"Your enrollment in '{enrollment.course.title}' has been confirmed by the administrator."
            )
            
            log_audit_event(request.user, 'payment', f"Manually confirmed enrollment of {enrollment.student.username} in {enrollment.course.title}", request)
            messages.success(request, f"Confirmed enrollment for {enrollment.student.username}")
        elif action == 'reject':
            enrollment.status = 'rejected'
            enrollment.save()
            
            # Notify Student
            Notification.objects.create(
                user=enrollment.student,
                message=f"Your enrollment in '{enrollment.course.title}' has been rejected by the administrator."
            )
            
            log_audit_event(request.user, 'payment', f"Rejected enrollment of {enrollment.student.username} in {enrollment.course.title}", request)
            messages.warning(request, f"Rejected enrollment for {enrollment.student.username}")
        elif action == 'delete':
            student_name = enrollment.student.username
            course_title = enrollment.course.title
            enrollment.delete()
            log_audit_event(request.user, 'user_op', f"Deleted enrollment record for {student_name} in {course_title}", request)
            messages.error(request, f"Enrollment for {student_name} was removed.")
    return redirect('courses:admin_enrollment_list')

@login_required
@user_passes_test(is_admin)
def admin_complaint_list(request):
    from .models import Complaint
    qs = Complaint.objects.select_related('student').all().order_by('-created_at')
    status_filter = request.GET.get('status', 'all')
    if status_filter in ['pending', 'in_progress', 'resolved']:
        qs = qs.filter(status=status_filter)
    return render(request, 'courses/admin_complaint_list.html', {
        'complaints': qs,
        'active_status': status_filter
    })

@login_required
@user_passes_test(is_admin)
def admin_complaint_resolve(request, pk):
    if request.method == 'POST':
        from .models import Complaint
        from django.utils import timezone
        complaint = get_object_or_404(Complaint, pk=pk)
        remarks = request.POST.get('admin_remarks', '')
        status = request.POST.get('status', 'resolved')
        
        complaint.admin_remarks = remarks
        complaint.status = status
        if status == 'resolved':
            complaint.resolved_at = timezone.now()
        complaint.save()
        
        # Notify Student
        Notification.objects.create(
            user=complaint.student,
            message=f"Your support complaint regarding '{complaint.subject}' has been marked as {status.capitalize()}."
        )
        
        log_audit_event(request.user, 'user_op', f"Updated support ticket status: '{complaint.subject}' to {status}", request)
        messages.success(request, f"Complaint status updated to {complaint.get_status_display()}")
    return redirect('courses:admin_complaint_list')

@login_required
@user_passes_test(is_admin)
def admin_system_logs(request):
    from .models import AuditLog
    logs = AuditLog.objects.select_related('user').all().order_by('-created_at')
    
    # Event filtering
    event_filter = request.GET.get('event_type')
    if event_filter:
        logs = logs.filter(event_type=event_filter)
        
    return render(request, 'courses/admin_system_logs.html', {
        'logs': logs,
        'active_event': event_filter or 'all'
    })

@login_required
@user_passes_test(is_student)
def student_complaint_list(request):
    from .models import Complaint
    from .forms import ComplaintForm
    complaints = Complaint.objects.filter(student=request.user).order_by('-created_at')
    
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.student = request.user
            complaint.save()
            log_audit_event(request.user, 'security', f"Student filed support complaint: {complaint.subject}", request)
            messages.success(request, "Your support request has been submitted successfully.")
            return redirect('courses:student_complaint_list')
    else:
        form = ComplaintForm()
        
    return render(request, 'courses/student_complaints.html', {
        'complaints': complaints,
        'form': form
    })

@login_required
@user_passes_test(is_student)
def certificate_view(request, pk):
    cert_request = get_object_or_404(CertificateRequest, pk=pk, student=request.user, status='approved')
    if not request.user.first_name or not request.user.last_name:
        messages.warning(request, "Please update your First Name and Last Name in your profile to view or download your certificate.")
        return redirect('accounts:profile')
    return render(request, 'courses/certificate_template.html', {
        'cert': cert_request,
        'course': cert_request.course,
        'user': request.user
    })


@login_required
def clear_search_history(request):
    """Clear all search history for the authenticated user."""
    if request.method == 'POST':
        SearchHistory.objects.filter(user=request.user).delete()
        messages.success(request, "Search history cleared.")
    return redirect(request.POST.get('next', 'courses:course_catalog'))


@login_required
@user_passes_test(is_student)
def student_recommendations(request):
    """API-style view that returns recommended courses as JSON."""
    recommended = _get_recommended_courses(request.user, limit=6)
    data = [
        {
            'id': c.id,
            'title': c.title,
            'category': c.category,
            'level': c.level,
            'price': str(c.price),
            'thumbnail': c.thumbnail.url if c.thumbnail else None,
        }
        for c in recommended
    ]
    return JsonResponse({'recommendations': data})


# --- Course Reporting ---

@login_required
def report_course(request, pk):
    """Allow any logged-in user to submit a report against a course."""
    course = get_object_or_404(Course, pk=pk)
    if request.method == 'POST':
        form = CourseReportForm(request.POST)
        if form.is_valid():
            report = form.save(commit=False)
            report.course = course
            report.reporter = request.user
            report.save()
            log_audit_event(
                request.user, 'security',
                f"Course report filed: '{course.title}' — reason: {report.get_reason_display()}",
                request
            )
            # Notify all admins
            admins = CustomUser.objects.filter(role='admin')
            for admin_user in admins:
                Notification.objects.create(
                    user=admin_user,
                    message=f"New course report: '{course.title}' reported by {request.user.username} for '{report.get_reason_display()}'. Please review."
                )
            messages.success(request, "Your report has been submitted. Our team will review it shortly.")
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, error if field == '__all__' else f"{field}: {error}")
    next_url = request.POST.get('next') or request.GET.get('next', '')
    return redirect(next_url or 'courses:course_catalog')


@login_required
@user_passes_test(is_admin)
def admin_course_reports(request):
    """Admin view listing all course reports."""
    qs = CourseReport.objects.select_related('course', 'reporter').order_by('-created_at')
    status_filter = request.GET.get('status', 'all')
    if status_filter in ['pending', 'under_review', 'resolved', 'dismissed']:
        qs = qs.filter(status=status_filter)
    pending_count = CourseReport.objects.filter(status='pending').count()
    return render(request, 'courses/admin_course_reports.html', {
        'reports': qs,
        'active_status': status_filter,
        'pending_count': pending_count,
    })


@login_required
@user_passes_test(is_admin)
def admin_course_report_action(request, pk):
    """Admin POST action to update the status / add remarks to a course report."""
    if request.method == 'POST':
        from django.utils import timezone
        report = get_object_or_404(CourseReport, pk=pk)
        remarks = request.POST.get('admin_remarks', '')
        status = request.POST.get('status', 'under_review')
        report.admin_remarks = remarks
        report.status = status
        if status in ('resolved', 'dismissed'):
            report.resolved_at = timezone.now()
        report.save()
        # Notify the reporter
        Notification.objects.create(
            user=report.reporter,
            message=f"Your report about '{report.course.title}' has been updated to: {report.get_status_display()}."
        )
        log_audit_event(
            request.user, 'course',
            f"Course report #{pk} for '{report.course.title}' updated to {status}",
            request
        )
        messages.success(request, f"Report status updated to {report.get_status_display()}.")
    return redirect('courses:admin_course_reports')

