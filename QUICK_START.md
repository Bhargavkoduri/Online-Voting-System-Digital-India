# Face Verification - Quick Start

## Immediate Steps to Get Started

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

**Windows users** - If `dlib` fails, try:
```bash
pip install cmake
pip install dlib-binary
pip install face-recognition
```

### 2. Run Migrations
```bash
python manage.py makemigrations accounts
python manage.py migrate
```

### 3. Start Server
```bash
python manage.py runserver
```

### 4. Test the Feature
1. Go to http://127.0.0.1:8000/register/
2. Register a new user
3. You'll be redirected to face registration
4. Allow camera access and capture your face
5. Log out and log back in
6. Try to vote - you'll be asked to verify your face first

## Key URLs
- Face Registration: `/register-face/`
- Face Verification: `/verify-face/`
- Save Face API: `/save-face/` (POST)
- Check Face API: `/check-face/` (POST)

## Important Notes
- Face embeddings are stored as JSON in the database (not images)
- Face verification is session-based and cleared after voting
- Camera permissions are required in the browser
- Works best with good lighting and clear face visibility

For detailed setup instructions, see `FACE_VERIFICATION_SETUP.md`

