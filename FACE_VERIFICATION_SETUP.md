# Face Verification Setup Guide

This guide will help you set up the Face Verification feature for your Django Online Voting System.

## Prerequisites

1. Python 3.8 or higher
2. Django 5.2.4 or higher
3. Webcam/camera access
4. Modern web browser (Chrome, Firefox, or Edge)

## Installation Steps

### 1. Install Python Dependencies

Install the required packages using pip:

```bash
pip install -r requirements.txt
```

**Note for Windows Users:**
- `dlib` (required by `face_recognition`) can be tricky to install on Windows
- If you encounter issues, try:
  ```bash
  pip install cmake
  pip install dlib
  pip install face-recognition
  ```
- Alternatively, you can use pre-built wheels:
  ```bash
  pip install dlib-binary
  pip install face-recognition
  ```

**Note for Linux/Mac Users:**
- You may need to install system dependencies first:
  ```bash
  # Ubuntu/Debian
  sudo apt-get install build-essential cmake libopenblas-dev liblapack-dev libx11-dev libgtk-3-dev
  
  # macOS
  brew install cmake
  ```

### 2. Run Database Migrations

After installing dependencies, create and apply the database migration for the new `face_encoding` field:

```bash
python manage.py makemigrations accounts
python manage.py migrate
```

### 3. Collect Static Files (if needed)

If you're using a production server, collect static files:

```bash
python manage.py collectstatic
```

### 4. Run the Development Server

```bash
python manage.py runserver
```

## Usage Flow

### Registration Flow:
1. User registers with their details (including Aadhaar number)
2. After registration, user is automatically logged in and redirected to Face Registration page
3. User grants camera permission
4. User captures their face image
5. System generates 128-dimensional face embedding and stores it
6. User can now proceed to vote

### Voting Flow:
1. User logs in
2. User clicks "Vote Now"
3. System checks if face is verified (via session)
4. If not verified, user is redirected to Face Verification page
5. User grants camera permission
6. User captures live face image
7. System compares live face with stored face embedding
8. If match is found, user is redirected to voting page
9. User casts their vote
10. Face verification session is cleared after voting

## API Endpoints

- `GET /register-face/` - Face registration page
- `POST /save-face/` - Save face encoding (JSON: `{"image": "base64_string"}`)
- `GET /verify-face/` - Face verification page
- `POST /check-face/` - Verify face match (JSON: `{"image": "base64_string"}`)

## Security Features

1. **CSRF Protection**: All POST requests include CSRF tokens
2. **Session-based Verification**: Face verification status stored in session (cleared after voting)
3. **No Image Storage**: Only face embeddings (128-d vectors) are stored, not actual images
4. **Login Required**: All face-related endpoints require authentication

## Troubleshooting

### Camera Not Working
- Ensure browser has camera permissions
- Check if camera is being used by another application
- Try refreshing the page

### Face Not Detected
- Ensure good lighting
- Remove face coverings (masks, sunglasses)
- Look directly at the camera
- Ensure face is centered in frame

### Installation Issues
- If `dlib` installation fails, try using conda:
  ```bash
  conda install -c conda-forge dlib
  pip install face-recognition
  ```
- For Windows, consider using WSL (Windows Subsystem for Linux)

### Face Verification Fails
- Tolerance is set to 0.6 (lower = stricter)
- Try re-registering your face if verification consistently fails
- Ensure similar lighting conditions during registration and verification

## Technical Details

- **Face Recognition Library**: `face_recognition` (uses dlib's face recognition model)
- **Encoding Dimension**: 128-dimensional vector
- **Storage Format**: JSON array of floats in TextField
- **Comparison Method**: Euclidean distance with tolerance threshold
- **Image Format**: JPEG, base64 encoded for transmission

## Files Modified/Created

### Modified Files:
- `accounts/models.py` - Added `face_encoding` field and helper methods
- `accounts/views.py` - Added face registration and verification views
- `accounts/urls.py` - Added face-related URL patterns
- `voting/views.py` - Added face verification check before voting
- `accounts/templates/accounts/home.html` - Added face registration reminder

### New Files:
- `accounts/face_utils.py` - Face recognition utility functions
- `accounts/templates/accounts/register_face.html` - Face registration template
- `accounts/templates/accounts/verify_face.html` - Face verification template
- `static/webcam.js` - Webcam utility JavaScript
- `requirements.txt` - Python dependencies

## Testing

1. Register a new user
2. Complete face registration
3. Log out and log back in
4. Try to vote - should redirect to face verification
5. Verify face and complete voting

## Production Considerations

1. **HTTPS Required**: Face verification should only work over HTTPS in production
2. **Database**: Consider using PostgreSQL for better JSON support (though current implementation works with SQLite)
3. **Performance**: Face recognition can be CPU-intensive; consider using a task queue (Celery) for production
4. **Error Handling**: Add more robust error handling and logging
5. **Rate Limiting**: Consider adding rate limiting to prevent abuse

## Support

For issues or questions, please check:
- Django documentation: https://docs.djangoproject.com/
- face_recognition library: https://github.com/ageitgey/face_recognition

