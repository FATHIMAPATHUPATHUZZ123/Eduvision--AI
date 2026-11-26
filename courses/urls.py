from django.urls import path
from . import views

app_name = 'courses'

urlpatterns = [
    # Instructor URLs
    path('instructor/dashboard/', views.instructor_dashboard, name='instructor_dashboard'),
    path('instructor/courses/', views.instructor_course_library, name='instructor_course_library'),
    path('instructor/students/', views.instructor_students, name='instructor_students'),
    path('instructor/certificates/', views.instructor_certificates, name='instructor_certificates'),
    path('instructor/submissions/', views.instructor_submissions, name='instructor_submissions'),

    path('instructor/course/create/', views.course_create, name='course_create'),
    path('instructor/course/<int:pk>/edit/', views.course_update, name='course_update'),
    path('instructor/course/<int:course_id>/module/add/', views.module_create, name='module_create'),
    path('instructor/module/<int:pk>/', views.module_detail, name='module_detail'),
    
    # Instructor Content Management
    path('instructor/module/<int:module_id>/video/add/', views.video_lecture_create, name='video_create'),
    path('instructor/module/<int:module_id>/material/add/', views.study_material_create, name='material_create'),
    path('instructor/module/<int:module_id>/assignment/add/', views.assignment_create, name='assignment_create'),
    
    # Instructor Exam Management
    path('instructor/course/<int:course_id>/exam/add/', views.exam_create, name='exam_create'),
    path('instructor/exam/<int:pk>/', views.exam_detail, name='exam_detail'),
    path('instructor/exam/<int:exam_id>/question/add/', views.question_create, name='question_create'),
    path('instructor/question/<int:question_id>/choice/add/', views.choice_create, name='choice_create'),
    path('instructor/question/<int:question_id>/edit/', views.question_edit, name='question_edit'),
    path('instructor/question/<int:question_id>/delete/', views.question_delete, name='question_delete'),
    path('instructor/choice/<int:choice_id>/edit/', views.choice_edit, name='choice_edit'),
    path('instructor/choice/<int:choice_id>/delete/', views.choice_delete, name='choice_delete'),
    
    # Instructor Grading
    path('instructor/assignment/<int:assignment_id>/submissions/', views.submission_list, name='submission_list'),
    path('instructor/submission/<int:pk>/grade/', views.grade_submission, name='grade_submission'),
    
    # Student URLs
    path('catalog/', views.course_catalog, name='course_catalog'),
    path('catalog/<int:pk>/', views.course_detail, name='course_detail'),
    path('catalog/<int:pk>/enroll/', views.enroll_course, name='enroll_course'),
    path('catalog/<int:pk>/payment/', views.course_payment, name='course_payment'),
    path('catalog/<int:pk>/payment/success/', views.payment_success, name='payment_success'),
    path('classroom/<int:pk>/', views.classroom, name='classroom'),
    
    # Student Interaction
    path('api/video-progress/<int:video_id>/', views.video_progress_update, name='video_progress_update'),
    path('api/subtitle-progress/<int:subtitle_id>/', views.subtitle_progress_update, name='subtitle_progress_update'),
    path('assignment/<int:assignment_id>/submit/', views.assignment_submission, name='assignment_submit'),
    path('exam/<int:pk>/take/', views.exam_take, name='exam_take'),
    path('classroom/<int:pk>/request-certificate/', views.request_certificate, name='request_certificate'),
    path('catalog/<int:pk>/rate/', views.submit_rating, name='submit_rating'),
    path('instructor/certificate-request/<int:pk>/manage/', views.manage_certificate_request, name='manage_certificate_request'),
    path('certificate/<int:pk>/view/', views.certificate_view, name='certificate_view'),
    path('catalog/clear-history/', views.clear_search_history, name='clear_search_history'),
    path('api/recommendations/', views.student_recommendations, name='student_recommendations'),
    
    # Admin URLs
    path('admin-panel/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-panel/courses/', views.admin_course_list, name='admin_course_list'),
    path('admin-panel/review/<int:pk>/', views.admin_course_approval, name='admin_course_review'),
    path('admin-panel/login/', views.admin_login, name='admin_login'),
    path('admin-panel/users/', views.admin_user_list, name='admin_user_list'),
    path('admin-panel/user/<int:pk>/toggle-staff/', views.admin_user_toggle_staff, name='admin_user_toggle_staff'),
    path('admin-panel/user/<int:pk>/manage/', views.admin_user_manage, name='admin_user_manage'),
    path('admin-panel/enrollments/', views.admin_enrollment_list, name='admin_enrollment_list'),
    path('admin-panel/enrollment/<int:pk>/manage/', views.admin_enrollment_manage, name='admin_enrollment_manage'),
    path('admin-panel/complaints/', views.admin_complaint_list, name='admin_complaint_list'),
    path('admin-panel/complaint/<int:pk>/resolve/', views.admin_complaint_resolve, name='admin_complaint_resolve'),
    path('admin-panel/logs/', views.admin_system_logs, name='admin_system_logs'),
    path('support/complaints/', views.student_complaint_list, name='student_complaint_list'),

    # Course Reports
    path('catalog/<int:pk>/report/', views.report_course, name='report_course'),
    path('admin-panel/course-reports/', views.admin_course_reports, name='admin_course_reports'),
    path('admin-panel/course-report/<int:pk>/action/', views.admin_course_report_action, name='admin_course_report_action'),
]
