from django import forms
from django.forms import inlineformset_factory
from .models import Course, CourseSubtitle, Module, VideoLecture, StudyMaterial, Assignment, Submission, Exam, Question, Choice, Rating, Complaint, CourseReport


class BaseModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({
                'class': 'glass-input w-full p-3'
            })

class CourseForm(BaseModelForm):
    class Meta:
        model = Course
        fields = ['title', 'description', 'thumbnail', 'category', 'level', 'price', 'status']

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price

class CourseSubtitleForm(BaseModelForm):
    class Meta:
        model = CourseSubtitle
        fields = ['title', 'youtube_url', 'order']
        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'e.g. Introduction to Variables',
            }),
            'youtube_url': forms.URLInput(attrs={
                'placeholder': 'https://www.youtube.com/watch?v=...',
            }),
            'order': forms.NumberInput(attrs={
                'placeholder': '1',
                'min': '0',
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title')
        youtube_url = cleaned_data.get('youtube_url')
        
        if title or youtube_url:
            if not title:
                self.add_error('title', "Please provide a title for this subtopic.")
            if not youtube_url:
                self.add_error('youtube_url', "Please provide a YouTube video URL.")
            else:
                import re
                pattern = r'(?:https?://)?(?:www\.)?(?:youtube\.com/(?:[^/]+/.+/|(?:v|e(?:mbed)?)/|.*[?&]v=)|youtu\.be/)([^"&?/ ]{11})'
                if not re.search(pattern, youtube_url):
                    self.add_error('youtube_url', "Please provide a valid YouTube video URL.")
        return cleaned_data

SubtitleInlineFormSet = inlineformset_factory(
    Course,
    CourseSubtitle,
    form=CourseSubtitleForm,
    extra=1,
    can_delete=True,
    min_num=0,
    validate_min=False,
)

class ModuleForm(BaseModelForm):
    class Meta:
        model = Module
        fields = ['title', 'description', 'order']

class VideoLectureForm(BaseModelForm):
    class Meta:
        model = VideoLecture
        fields = ['title', 'youtube_url', 'duration']
        widgets = {
            'youtube_url': forms.URLInput(attrs={
                'placeholder': 'https://www.youtube.com/watch?v=...',
            }),
            'duration': forms.TextInput(attrs={
                'placeholder': 'e.g. 10:30',
            }),
        }

    def __init__(self, *args, **kwargs):
        self.module = kwargs.pop('module', None)
        super().__init__(*args, **kwargs)
        self.fields['youtube_url'].required = True
        self.fields['youtube_url'].label = 'YouTube Video URL'

    def clean(self):
        cleaned_data = super().clean()
        title = cleaned_data.get('title')
        youtube_url = cleaned_data.get('youtube_url')

        if not youtube_url:
            raise forms.ValidationError("A YouTube URL is required to add a video lecture.")

        import re
        pattern = r'(?:https?://)?(?:www\.)?(?:youtube\.com/(?:[^/]+/.+/|(?:v|e(?:mbed)?)/|.*[?&]v=)|youtu\.be/)([^"&?/ ]{11})'
        if not re.search(pattern, youtube_url):
            raise forms.ValidationError("Please provide a valid YouTube video URL.")

        if title and self.module:
            from AI.video_relevance import verify_video_relevance
            course = self.module.course
            is_relevant, reason = verify_video_relevance(
                video_title=title,
                video_filename="youtube.mp4",
                course_title=course.title,
                course_description=course.description,
                course_category=course.category
            )
            if not is_relevant:
                raise forms.ValidationError(
                    f"Validation failed: The video content is not related to this course. ({reason})"
                )
        return cleaned_data

class StudyMaterialForm(BaseModelForm):
    class Meta:
        model = StudyMaterial
        fields = ['title', 'file']

class AssignmentForm(BaseModelForm):
    class Meta:
        model = Assignment
        fields = ['title', 'description', 'due_date']
        widgets = {
            'due_date': forms.DateTimeInput(attrs={'type': 'datetime-local'})
        }

class SubmissionForm(BaseModelForm):
    class Meta:
        model = Submission
        fields = ['file']
        widgets = {
            'file': forms.FileInput(attrs={'accept': 'application/pdf'})
        }

class ExamForm(BaseModelForm):
    class Meta:
        model = Exam
        fields = ['title', 'description', 'duration_minutes']

class QuestionForm(BaseModelForm):
    class Meta:
        model = Question
        fields = ['text', 'order']

class ChoiceForm(BaseModelForm):
    class Meta:
        model = Choice
        fields = ['text', 'is_correct']
        widgets = {
            'is_correct': forms.CheckboxInput(attrs={'class': 'w-5 h-5 text-accent bg-surface border-outline-variant rounded focus:ring-accent'})
        }

class RatingForm(BaseModelForm):
    class Meta:
        model = Rating
        fields = ['stars', 'review']
        widgets = {
            'stars': forms.Select(choices=[(i, f"{i} Stars") for i in range(1, 6)]),
            'review': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Share your experience with this course...'})
        }

class ComplaintForm(BaseModelForm):
    class Meta:
        model = Complaint
        fields = ['subject', 'description']
        widgets = {
            'subject': forms.TextInput(attrs={'placeholder': 'Enter a brief subject for your complaint...'}),
            'description': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Describe your complaint in detail...'}),
        }


class CourseReportForm(BaseModelForm):
    class Meta:
        model = CourseReport
        fields = ['reason', 'description']
        widgets = {
            'reason': forms.Select(attrs={'class': 'glass-input w-full p-3'}),
            'description': forms.Textarea(attrs={
                'rows': 5,
                'placeholder': 'Describe the issue in detail. The more specific you are, the faster we can investigate...',
            }),
        }
