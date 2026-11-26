from django.db import models
from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.utils import timezone

class Course(models.Model):
    STATUS_CHOICES = (
        ('draft', 'Draft'),
        ('pending', 'Pending Approval'),
        ('published', 'Published'),
    )
    
    LEVEL_CHOICES = (
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('expert', 'Expert'),
        ('all_levels', 'All Levels'),
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    thumbnail = models.ImageField(upload_to='course_thumbnails/', null=True, blank=True)
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'instructor'},
        related_name='courses_taught'
    )
    category = models.CharField(max_length=100)
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='beginner')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    @property
    def average_rating(self):
        avg = self.ratings.aggregate(models.Avg('stars'))['stars__avg']
        return avg if avg else 0

    @property
    def rating_count(self):
        return self.ratings.count()

class CourseSubtitle(models.Model):
    """A subtitle (topic/section) for a course, each with an embedded YouTube video."""
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='subtitles')
    title = models.CharField(max_length=200, help_text="Subtitle or topic title")
    youtube_url = models.URLField(help_text="YouTube video URL for this subtitle")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.course.title} — {self.title}"

    @property
    def youtube_id(self):
        import re
        if not self.youtube_url:
            return None
        pattern = r'(?:https?://)?(?:www\.)?(?:youtube\.com/(?:[^/]+/.+/|(?:v|e(?:mbed)?)/|.*[?&]v=)|youtu\.be/)([^"&?/ ]{11})'
        match = re.search(pattern, self.youtube_url)
        return match.group(1) if match else None

    @property
    def youtube_embed_url(self):
        yt_id = self.youtube_id
        if yt_id:
            return f"https://www.youtube-nocookie.com/embed/{yt_id}"
        return None


class Rating(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='ratings')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    stars = models.IntegerField(default=5)
    review = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['course', 'student'], name='unique_course_rating')
        ]

    def __str__(self):
        return f"{self.course.title} - {self.stars} stars"

class Module(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.course.title} - {self.title}"

class Enrollment(models.Model):
    STATUS_CHOICES = (
        ('pending_payment', 'Pending Payment'),
        ('requested', 'Requested'),
        ('confirmed', 'Confirmed'),
        ('rejected', 'Rejected'),
    )
    
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'student'},
        related_name='enrollments'
    )
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrollment_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending_payment')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['student', 'course'], name='unique_enrollment')
        ]

    def __str__(self):
        return f"{self.student.username} -> {self.course.title} ({self.get_status_display()})"

    @property
    def progress(self):
        from .models import VideoLecture, VideoProgress
        total_videos = VideoLecture.objects.filter(module__course=self.course).count()
        if total_videos == 0:
            return 0
        completed = VideoProgress.objects.filter(
            student=self.student,
            video__module__course=self.course,
            is_completed=True
        ).count()
        return int((completed / total_videos) * 100)

class Payment(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='payments')
    razorpay_order_id = models.CharField(max_length=100, db_index=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=100, blank=True, null=True)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment for {self.course.title} by {self.student.username}"

class VideoLecture(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='video_lectures')
    title = models.CharField(max_length=200)
    video_file = models.FileField(upload_to='videos/', blank=True, null=True)
    youtube_url = models.URLField(blank=True, null=True, help_text="Alternatively, provide a YouTube URL for embedding")
    duration = models.CharField(max_length=10, help_text="e.g. 0:30 or 1:00", default="0:00")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    @property
    def youtube_id(self):
        import re
        if not self.youtube_url:
            return None
        pattern = r'(?:https?://)?(?:www\.)?(?:youtube\.com/(?:[^/]+/.+/|(?:v|e(?:mbed)?)/|.*[?&]v=)|youtu\.be/)([^"&?/ ]{11})'
        match = re.search(pattern, self.youtube_url)
        return match.group(1) if match else None

    @property
    def youtube_embed_url(self):
        yt_id = self.youtube_id
        if yt_id:
            return f"https://www.youtube-nocookie.com/embed/{yt_id}"
        return None

class StudyMaterial(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='study_materials')
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='materials/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class VideoProgress(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={'role': 'student'})
    video = models.ForeignKey(VideoLecture, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['student', 'video'], name='unique_video_progress')
        ]

class Assignment(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='assignments')
    title = models.CharField(max_length=200)
    description = models.TextField()
    due_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Submission(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={'role': 'student'})
    file = models.FileField(upload_to='submissions/', validators=[FileExtensionValidator(allowed_extensions=['pdf'])])
    submitted_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    grade = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    feedback = models.TextField(blank=True)

    def __str__(self):
        return f"{self.student.username} - {self.assignment.title}"

class Exam(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='exams')
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='exams', null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(help_text="Duration in minutes", default=30)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Question(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.text

class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text

class StudentAnswer(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={'role': 'student'})
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_choice = models.ForeignKey(Choice, on_delete=models.CASCADE)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['student', 'exam', 'question'], name='unique_student_answer')
        ]

class ExamResult(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={'role': 'student'})
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='results')
    score = models.IntegerField()           # number of correct answers
    total_questions = models.IntegerField()
    marks_obtained = models.IntegerField(default=0)  # correct_answers * 2
    total_marks = models.IntegerField(default=20)    # total_questions * 2
    percentage = models.DecimalField(max_digits=5, decimal_places=2)
    passed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.username} - {self.exam.title} - {self.marks_obtained}/{self.total_marks}"
class CertificateRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    )
    
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={'role': 'student'})
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='certificate_requests')
    request_date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    instructor_remarks = models.TextField(blank=True)
    certificate_file = models.FileField(upload_to='certificates/', null=True, blank=True)
    generated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['student', 'course'], name='unique_certificate_request')
        ]

    def __str__(self):
        return f"Cert Request: {self.student.username} for {self.course.title}"

    @property
    def grade(self):
        approved_submissions = Submission.objects.filter(
            student=self.student,
            assignment__module__course=self.course,
            status='approved',
            grade__isnull=False
        )
        if not approved_submissions.exists():
            return 'N/A'
        
        total_grade = sum(submission.grade for submission in approved_submissions)
        avg_grade = total_grade / approved_submissions.count()
        
        if avg_grade >= 90:
            return 'A'
        elif avg_grade >= 80:
            return 'B'
        elif avg_grade >= 70:
            return 'C'
        elif avg_grade >= 60:
            return 'D'
        else:
            return 'F'


class SearchHistory(models.Model):
    """Persists student search history across sessions (linked to user account)."""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='search_history'
    )
    query = models.CharField(max_length=255)
    searched_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-searched_at']

    def __str__(self):
        return f"{self.user.username}: {self.query}"


class StudentInterest(models.Model):
    """Tracks categories/topics a student is interested in (inferred from enrollments & searches)."""
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='interests'
    )
    category = models.CharField(max_length=100)
    weight = models.FloatField(default=1.0)  # higher = stronger interest
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['student', 'category'], name='unique_student_interest')
        ]
        ordering = ['-weight']

    def __str__(self):
        return f"{self.student.username} → {self.category} ({self.weight})"


class Complaint(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending Review'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    )
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        limit_choices_to={'role': 'student'},
        related_name='complaints'
    )
    subject = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Complaint: {self.subject} by {self.student.username}"


class AuditLog(models.Model):
    EVENT_TYPES = (
        ('login', 'User Login'),
        ('failed_login', 'Failed Login'),
        ('payment', 'Payment Event'),
        ('course', 'Course Management'),
        ('user_op', 'User Operations'),
        ('security', 'Security Alert'),
    )
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES)
    message = models.TextField()
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True
    )
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_event_type_display()}] {self.message} at {self.created_at}"


class SubtitleProgress(models.Model):
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={'role': 'student'})
    subtitle = models.ForeignKey(CourseSubtitle, on_delete=models.CASCADE)
    is_completed = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['student', 'subtitle'], name='unique_subtitle_progress')
        ]

    def __str__(self):
        return f"{self.student.username} - {self.subtitle.title} (Completed: {self.is_completed})"


class CourseReport(models.Model):
    REASON_CHOICES = (
        ('inappropriate_content', 'Inappropriate Content'),
        ('misleading_info', 'Misleading Information'),
        ('poor_quality', 'Poor Course Quality'),
        ('technical_issues', 'Technical Issues'),
        ('copyright', 'Copyright Violation'),
        ('other', 'Other'),
    )
    STATUS_CHOICES = (
        ('pending', 'Pending Review'),
        ('under_review', 'Under Review'),
        ('resolved', 'Resolved'),
        ('dismissed', 'Dismissed'),
    )

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='reports')
    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='course_reports'
    )
    reason = models.CharField(max_length=40, choices=REASON_CHOICES)
    description = models.TextField(help_text='Provide specific details about your concern.')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Report: {self.course.title} by {self.reporter.username} ({self.reason})"

