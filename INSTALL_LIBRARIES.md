# Library Installation Guide for Face Verification (DeepFace)

## Required Libraries

The face verification feature uses **DeepFace** (compatible with Python 3.13 and Windows):

1. **Django** (>=5.2.4) - Web framework (likely already installed)
2. **deepface** (>=0.0.79) - Face detection and encoding
3. **tensorflow** (>=2.13.0) - Deep learning framework (required by DeepFace)
4. **numpy** (>=1.24.0) - Numerical operations
5. **Pillow** (>=10.0.0) - Image processing
6. **opencv-python** (>=4.8.0) - Computer vision library

## Installation Instructions

### Method 1: Install from requirements.txt (Easiest)

```bash
pip install -r requirements.txt
```

**Note:** TensorFlow installation may take 5-10 minutes on first install.

### Method 2: Install Individually

```bash
pip install Django>=5.2.4
pip install numpy>=1.24.0
pip install Pillow>=10.0.0
pip install opencv-python>=4.8.0
pip install tensorflow>=2.13.0
pip install deepface>=0.0.79
```

---

## Windows Installation (Python 3.13 Compatible)

DeepFace works perfectly on Windows with Python 3.13 - **no C++ compilation needed!**

```bash
# Simple installation
pip install -r requirements.txt
```

That's it! No special steps required.

---

## Linux Installation

```bash
# Install Python packages
pip install -r requirements.txt
```

No system dependencies needed (unlike dlib/face_recognition).

---

## macOS Installation

```bash
# Install Python packages
pip install -r requirements.txt
```

No Homebrew dependencies needed.

---

## Verify Installation

After installation, verify that all libraries are installed correctly:

```bash
python -c "import django; print('Django:', django.get_version())"
python -c "from deepface import DeepFace; print('DeepFace: OK')"
python -c "import tensorflow as tf; print('TensorFlow:', tf.__version__)"
python -c "import numpy; print('numpy:', numpy.__version__)"
python -c "import PIL; print('Pillow: OK')"
python -c "import cv2; print('OpenCV:', cv2.__version__)"
```

If all commands run without errors, you're good to go!

---

## Troubleshooting

### Issue: "No module named 'deepface'"

**Solution:**
```bash
pip install deepface
```

### Issue: TensorFlow installation fails or is slow

**Solution:** TensorFlow is a large package (~500MB). Be patient, or try:
```bash
# Install TensorFlow CPU version explicitly
pip install tensorflow-cpu
pip install deepface
```

### Issue: "ImportError: cannot import name 'DeepFace'"

**Solution:** Make sure you have the latest version:
```bash
pip install --upgrade deepface
```

### Issue: TensorFlow warnings about CPU optimizations

**Solution:** These are just warnings and won't affect functionality. You can ignore them.

### Issue: Slow face processing

**Note:** First call may take 5-10 seconds (model loading). Subsequent calls are faster (1-3 seconds).

### Issue: Out of memory errors

**Solution:** TensorFlow models require ~200-500MB RAM. Close other applications if needed.

---

## Quick Test

Create a test file `test_deepface.py`:

```python
from deepface import DeepFace
import numpy as np

print("Testing DeepFace installation...")
print("DeepFace imported successfully!")

# Test embedding generation (requires an image file)
# embedding = DeepFace.represent(img_path="test.jpg", model_name="Facenet")
# print("Embedding generated:", len(embedding[0]['embedding']), "dimensions")
```

Run it:
```bash
python test_deepface.py
```

If it runs without errors, everything is installed correctly!

---

## Advantages of DeepFace over face_recognition

✅ **Python 3.13 Compatible** - Works with latest Python  
✅ **Windows Friendly** - No C++ compilation needed  
✅ **Multiple Models** - Supports various face recognition models  
✅ **Active Development** - Regularly updated  
✅ **No dlib Dependency** - Simpler installation  

---

## Next Steps

After installing all libraries:

1. Run migrations:
   ```bash
   python manage.py makemigrations accounts
   python manage.py migrate
   ```

2. Start your server:
   ```bash
   python manage.py runserver
   ```

3. Test the face verification feature!

---

## Performance Expectations

- **First face processing**: 5-10 seconds (model loading)
- **Subsequent processing**: 1-3 seconds per face
- **Memory usage**: ~200-500MB RAM
- **Disk space**: ~500MB for TensorFlow models

---

## Support

For DeepFace documentation: https://github.com/serengil/deepface
