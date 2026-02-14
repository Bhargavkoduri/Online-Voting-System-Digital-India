from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
import json
from .forms import UserRegistrationForm, UserLoginForm
from .models import User
from .face_utils import generate_embedding_from_base64, compare_embeddings


def home(request):
    """Home/Landing page"""
    from voting.models import Candidate, Vote
    
    # Get candidates for display
    candidates = Candidate.objects.all().select_related('party').order_by('name')[:6]
    
    # Check if user has voted (if authenticated)
    has_voted = False
    if request.user.is_authenticated:
        has_voted = Vote.objects.filter(user=request.user).exists()
    
    context = {
        'candidates': candidates,
        'has_voted': has_voted,
    }
    return render(request, 'accounts/home.html', context)


def register_view(request):
    """User registration view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            # Save user - UserCreationForm.save() handles password hashing
            user = form.save()
            # Set role after saving
            user.role = User.Roles.VOTER
            user.save()
            # Log the user in automatically
            login(request, user)
            messages.success(request, 'Registration successful! Please register your face.')
            # Redirect to face registration
            return redirect('register_face')
        else:
            # Display form errors
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome, {user.get_full_name() or user.username}!')
                # Always redirect to home page after login
                return redirect('home')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = UserLoginForm()
    
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """Logout view"""
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required
def register_face(request):
    """Face registration page - capture and store face encoding"""
    if request.user.has_face_encoding():
        messages.info(request, 'Face already registered. You can re-register if needed.')
    
    return render(request, 'accounts/register_face.html')


@login_required
@require_http_methods(["POST"])
def save_face_encoding(request):
    """API endpoint to save face encoding from captured image"""
    try:
        data = json.loads(request.body)
        image_data = data.get('image')
        
        if not image_data:
            return JsonResponse({'success': False, 'error': 'No image data provided'}, status=400)
        
        # Generate face embedding
        encoding = generate_embedding_from_base64(image_data)
        
        if not encoding:
            return JsonResponse({
                'success': False, 
                'error': 'No face detected in the image. Please ensure your face is clearly visible.'
            }, status=400)
        
        # Save encoding to user
        request.user.set_face_encoding(encoding)
        request.user.save()
        
        return JsonResponse({
            'success': True, 
            'message': 'Face registered successfully!'
        })
    
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Invalid JSON data'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


@login_required
def verify_face(request):
    """Face verification page - verify face before voting"""
    if not request.user.has_face_encoding():
        messages.warning(request, 'Please register your face first before voting.')
        return redirect('register_face')
    
    return render(request, 'accounts/verify_face.html')


@login_required
@require_http_methods(["POST"])
def check_face_match(request):
    """API endpoint to verify face match"""
    try:
        data = json.loads(request.body)
        image_data = data.get('image')
        
        if not image_data:
            return JsonResponse({'success': False, 'error': 'No image data provided'}, status=400)
        
        # Get stored encoding
        stored_encoding = request.user.get_face_encoding()
        
        if not stored_encoding:
            return JsonResponse({
                'success': False, 
                'error': 'No face registered. Please register your face first.'
            }, status=400)
        
        # Generate embedding from live image
        live_encoding = generate_embedding_from_base64(image_data)
        
        if not live_encoding:
            return JsonResponse({
                'success': False, 
                'error': 'No face detected in the image. Please ensure your face is clearly visible.'
            }, status=400)
        
        # Compare encodings
        is_match = compare_embeddings(stored_encoding, live_encoding, tolerance=0.6)
        
        if is_match:
            # Store verification in session
            request.session['face_verified'] = True
            return JsonResponse({
                'success': True, 
                'verified': True,
                'message': 'Face verified successfully!'
            })
        else:
            return JsonResponse({
                'success': True, 
                'verified': False,
                'message': 'Face does not match. Please try again.'
            })
    
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Invalid JSON data'}, status=400)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
