from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.urls import reverse_lazy
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import base64
import numpy as np
import cv2
import os

from .forms import CustomUserCreationForm, UserProfileForm
from .models import CustomUser

# Import FaceAIService from the AI folder
from AI.face_auth_system import FaceAIService

face_service = FaceAIService()

def signup_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            
            # If a face image was uploaded, process and save its encoding
            if user.face_image:
                try:
                    # Get absolute path to the uploaded image
                    image_path = user.face_image.path
                    encoding = face_service.get_face_encoding(image_path)
                    
                    if encoding is not None:
                        face_service.save_user_encoding(user.username, encoding)
                    else:
                        print(f"No face detected in uploaded image for {user.username}")
                except Exception as e:
                    print(f"Error processing face image for {user.username}: {e}")
            
            return redirect('accounts:login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('dashboard')
    else:
        form = AuthenticationForm()
    return render(request, 'accounts/login.html', {'form': form})

def logout_view(request):
    if request.method == 'POST' or request.method == 'GET':
        logout(request)
        return redirect('accounts:login')

@csrf_exempt
def face_login_api(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            username = data.get('username')
            image_data = data.get('image')

            if not username or not image_data:
                return JsonResponse({'status': 'error', 'message': 'Username and face capture required'})

            user = CustomUser.objects.filter(Q(username__iexact=username) | Q(email__iexact=username)).first()
            if not user:
                return JsonResponse({'status': 'error', 'message': 'User not found'})

            # Load the stored encoding for this user
            stored_encoding = face_service.load_user_encoding(user.username)
            if stored_encoding is None:
                return JsonResponse({'status': 'error', 'message': 'No Face ID data found for this user'})

            # Decode the base64 image from the browser
            format, imgstr = image_data.split(';base64,')
            image_bytes = base64.b64decode(imgstr)
            nparr = np.frombuffer(image_bytes, np.uint8)
            frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

            if frame is None:
                return JsonResponse({'status': 'error', 'message': 'Failed to decode image'})

            # Verify the face
            match, message = face_service.verify_face(frame, stored_encoding)

            if match:
                login(request, user)
                return JsonResponse({'status': 'success', 'message': 'Face ID Verified'})
            else:
                return JsonResponse({'status': 'error', 'message': message})

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})

    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)

@login_required
def profile_view(request):
    user = request.user
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=user)
        if form.is_valid():
            form.save()
            
            # If face image was updated, update encoding
            if 'face_image' in request.FILES:
                try:
                    image_path = user.face_image.path
                    encoding = face_service.get_face_encoding(image_path)
                    if encoding is not None:
                        face_service.save_user_encoding(user.username, encoding)
                except Exception as e:
                    print(f"Error updating face encoding: {e}")
                    
            return redirect('accounts:profile')
    else:
        form = UserProfileForm(instance=user)
    
    return render(request, 'accounts/profile.html', {
        'form': form,
        'user': user
    })

from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import Notification

@login_required
def notifications_view(request):
    notifications_qs = request.user.notifications.all()
    paginator = Paginator(notifications_qs, 10)  # 10 notifications per page
    page_number = request.GET.get('page')
    try:
        notifications = paginator.page(page_number)
    except PageNotAnInteger:
        notifications = paginator.page(1)
    except EmptyPage:
        notifications = paginator.page(paginator.num_pages)
        
    return render(request, 'accounts/notifications.html', {
        'notifications': notifications
    })

@login_required
def mark_notification_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save()
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.content_type == 'application/json':
        return JsonResponse({'status': 'success', 'unread_count': request.user.unread_notifications_count})
        
    return redirect(request.META.get('HTTP_REFERER', 'accounts:notifications'))

@login_required
def mark_all_notifications_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.content_type == 'application/json':
        return JsonResponse({'status': 'success'})
        
    return redirect(request.META.get('HTTP_REFERER', 'accounts:notifications'))
