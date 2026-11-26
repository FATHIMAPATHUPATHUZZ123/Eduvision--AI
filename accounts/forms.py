from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import CustomUser
from AI.face_auth_system import FaceAIService

face_service = FaceAIService()

class CustomUserCreationForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=[('student', 'Student'), ('instructor', 'Instructor')],
        required=True
    )
    qualification = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Qualification (e.g. PhD in Computer Science)'})
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'role', 'qualification', 'face_image',)

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        qualification = cleaned_data.get('qualification')
        if role == 'instructor' and not qualification:
            self.add_error('qualification', 'Qualification is required for instructors.')
        return cleaned_data

    def clean_face_image(self):
        face_image = self.cleaned_data.get('face_image')
        if face_image:
            try:
                face_image.seek(0)
                encoding = face_service.get_face_encoding(face_image)
                if encoding is None:
                    raise forms.ValidationError("No face detected in the image. Please upload a clear photo of your face.")
                
                username = self.cleaned_data.get('username')
                duplicate_user = face_service.find_duplicate_user(encoding, exclude_username=username)
                if duplicate_user:
                    raise forms.ValidationError("This face is already registered under another account.")
            except forms.ValidationError:
                raise
            except Exception as e:
                raise forms.ValidationError(f"Error processing face image: {str(e)}")
        return face_image

class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'role',)

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'qualification', 'profile_picture', 'face_image']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}),
            'qualification': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Qualification (e.g. PhD in Computer Science)'}),
            'face_image': forms.FileInput(attrs={'class': 'form-control-file'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        role = self.instance.role if self.instance else 'student'
        qualification = cleaned_data.get('qualification')
        if role == 'instructor' and not qualification:
            self.add_error('qualification', 'Qualification is required for instructors.')
        return cleaned_data

    def clean_face_image(self):
        face_image = self.cleaned_data.get('face_image')
        if face_image:
            try:
                face_image.seek(0)
                encoding = face_service.get_face_encoding(face_image)
                if encoding is None:
                    raise forms.ValidationError("No face detected in the image. Please upload a clear photo of your face.")
                
                current_username = self.instance.username if self.instance else None
                duplicate_user = face_service.find_duplicate_user(encoding, exclude_username=current_username)
                if duplicate_user:
                    raise forms.ValidationError("This face is already registered under another account.")
            except forms.ValidationError:
                raise
            except Exception as e:
                raise forms.ValidationError(f"Error processing face image: {str(e)}")
        return face_image
