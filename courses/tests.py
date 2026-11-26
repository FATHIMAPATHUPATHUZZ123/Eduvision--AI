from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from accounts.models import Notification
from courses.models import Course, Complaint, CourseReport

User = get_user_model()

class SupportResolutionTests(TestCase):
    def setUp(self):
        # Create users
        self.admin = User.objects.create_superuser(
            username='admin',
            email='admin@example.com',
            password='password123'
        )
        self.student = User.objects.create_user(
            username='student',
            email='student@example.com',
            password='password123',
            role='student'
        )
        self.instructor = User.objects.create_user(
            username='instructor',
            email='instructor@example.com',
            password='password123',
            role='instructor'
        )
        # Create course
        self.course = Course.objects.create(
            title="Test Course",
            description="A test course",
            instructor=self.instructor,
            category="Technology",
            price=0.00,
            status='published'
        )
        
    def test_complaint_resolution_sends_notification(self):
        # Create complaint
        complaint = Complaint.objects.create(
            student=self.student,
            subject="Technical Issue",
            description="Cannot access assignments"
        )
        self.assertEqual(complaint.status, 'pending')
        self.assertIsNone(complaint.resolved_at)
        
        # Log in as admin
        self.client.login(username='admin', password='password123')
        
        # Resolve complaint
        response = self.client.post(
            f'/courses/admin-panel/complaint/{complaint.id}/resolve/',
            {'status': 'resolved', 'admin_remarks': 'Resolved technical issue'}
        )
        
        self.assertEqual(response.status_code, 302)
        
        # Verify DB state
        complaint.refresh_from_db()
        self.assertEqual(complaint.status, 'resolved')
        self.assertEqual(complaint.admin_remarks, 'Resolved technical issue')
        self.assertIsNotNone(complaint.resolved_at)
        
        # Verify notification
        notifications = Notification.objects.filter(user=self.student)
        self.assertEqual(notifications.count(), 1)
        self.assertIn("marked as Resolved", notifications.first().message)

    def test_course_report_resolution_sends_notification(self):
        # Create course report
        report = CourseReport.objects.create(
            course=self.course,
            reporter=self.student,
            reason="technical_issues",
            description="Video buffering problems"
        )
        self.assertEqual(report.status, 'pending')
        self.assertIsNone(report.resolved_at)
        
        # Log in as admin
        self.client.login(username='admin', password='password123')
        
        # Resolve course report
        response = self.client.post(
            f'/courses/admin-panel/course-report/{report.id}/action/',
            {'status': 'resolved', 'admin_remarks': 'Course report investigated'}
        )
        
        self.assertEqual(response.status_code, 302)
        
        # Verify DB state
        report.refresh_from_db()
        self.assertEqual(report.status, 'resolved')
        self.assertEqual(report.admin_remarks, 'Course report investigated')
        self.assertIsNotNone(report.resolved_at)
        
        # Verify notification
        notifications = Notification.objects.filter(user=self.student)
        self.assertEqual(notifications.count(), 1)
        self.assertIn("updated to: Resolved", notifications.first().message)
