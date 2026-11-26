from django.contrib import admin
from .models import (
    Course, Module, VideoLecture, Assignment, Submission,
    Enrollment, Payment, SearchHistory, StudentInterest,
    Exam, Question, Choice, StudentAnswer, ExamResult, CertificateRequest, Rating,
    CourseSubtitle, CourseReport
)

@admin.register(VideoLecture)
class VideoLectureAdmin(admin.ModelAdmin):
    list_display = ('title', 'module', 'created_at')
    list_filter = ('module__course',)

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'module')
    list_filter = ('module__course',)

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('student', 'assignment', 'status', 'submitted_at')
    list_filter = ('status',)

class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 4

class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'module', 'created_at')
    list_filter = ('course', 'module')
    inlines = [QuestionInline]

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'exam', 'order')
    list_filter = ('exam',)
    inlines = [ChoiceInline]

@admin.register(CertificateRequest)
class CertificateRequestAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'status', 'request_date')
    list_filter = ('status',)

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'stars', 'created_at')
    list_filter = ('stars',)

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'amount', 'status', 'created_at')
    list_filter = ('status',)

class CourseSubtitleInline(admin.TabularInline):
    model = CourseSubtitle
    extra = 1
    fields = ('order', 'title', 'youtube_url')

@admin.register(CourseSubtitle)
class CourseSubtitleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')
    list_filter = ('course',)
    search_fields = ('title', 'course__title')

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'category', 'status', 'created_at')
    list_filter = ('status', 'category')
    search_fields = ('title', 'instructor__username')
    inlines = [CourseSubtitleInline]

@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order')
    list_filter = ('course',)

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'status', 'enrollment_date')
    list_filter = ('status', 'course')
    search_fields = ('student__username', 'course__title')

@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'query', 'searched_at')
    list_filter = ('searched_at',)
    search_fields = ('user__username', 'query')
    readonly_fields = ('searched_at',)

@admin.register(StudentInterest)
class StudentInterestAdmin(admin.ModelAdmin):
    list_display = ('student', 'category', 'weight', 'updated_at')
    list_filter = ('category',)
    search_fields = ('student__username', 'category')

@admin.register(ExamResult)
class ExamResultAdmin(admin.ModelAdmin):
    list_display = ('student', 'exam', 'marks_obtained', 'total_marks', 'percentage', 'passed', 'completed_at')
    list_filter = ('passed',)
    search_fields = ('student__username', 'exam__title')

@admin.register(CourseReport)
class CourseReportAdmin(admin.ModelAdmin):
    list_display = ('course', 'reporter', 'reason', 'status', 'created_at')
    list_filter = ('status', 'reason')
    search_fields = ('course__title', 'reporter__username')
    readonly_fields = ('created_at', 'resolved_at')
