"""
Face recognition utilities for Django Online Voting System
Uses DeepFace library for face detection and encoding
Compatible with Python 3.13 and Windows
"""
from deepface import DeepFace
import numpy as np
from PIL import Image
import io
import base64
import os
import tempfile
from django.core.files.uploadedfile import InMemoryUploadedFile

# Build/load the DeepFace model once at module import to avoid re-loading on every request.
# Building the model can still take time the first time the module is imported, but
# subsequent calls will reuse `MODEL` which greatly reduces latency per request.
try:
    MODEL = DeepFace.build_model("Facenet")
except Exception as _err:
    # If model build fails for any reason, fall back to letting DeepFace.represent
    # load the model per-call (slower). We intentionally don't raise here so the
    # server can still start; errors will surface during actual embedding attempts.
    MODEL = None

# Target maximum width/height for images we send to DeepFace. Smaller input sizes
# make inference much faster while usually preserving enough facial detail.
MAX_DIM = 320


def generate_embedding(image_file):
    """
    Generate face embedding from an image file using DeepFace
    
    Args:
        image_file: Django UploadedFile or file-like object
        
    Returns:
        list: Face encoding as list of floats, or None if no face detected
    """
    try:
        # Read image data
        if isinstance(image_file, InMemoryUploadedFile):
            image_data = image_file.read()
        else:
            image_data = image_file.read()
        
        # Resize image before saving to reduce inference time and upload size
        image = Image.open(io.BytesIO(image_data)).convert('RGB')
        image.thumbnail((MAX_DIM, MAX_DIM), Image.ANTIALIAS)

        # Save to temporary file (DeepFace needs a file path)
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
            image.save(tmp_file, format='JPEG', quality=80)
            tmp_path = tmp_file.name
        
        try:
            # Generate embedding using DeepFace with Facenet model (128-d vector)
            # If we successfully built the model at import time, pass it to
            # `represent()` which avoids reloading the model on every call.
            if MODEL is not None:
                embedding_obj = DeepFace.represent(
                    img_path=tmp_path,
                    model=MODEL,
                    enforce_detection=True
                )
            else:
                embedding_obj = DeepFace.represent(
                    img_path=tmp_path,
                    model_name="Facenet",
                    enforce_detection=True
                )
            
            # DeepFace.represent returns a list with one dict containing 'embedding'
            if embedding_obj and len(embedding_obj) > 0:
                embedding = embedding_obj[0]['embedding']
                # Convert numpy array to list of floats
                if isinstance(embedding, np.ndarray):
                    return embedding.tolist()
                return list(embedding)
            
            return None
            
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    except Exception as e:
        print(f"Error generating embedding: {str(e)}")
        # Clean up temp file on error
        if 'tmp_path' in locals() and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except:
                pass
        return None


def generate_embedding_from_base64(base64_string):
    """
    Generate face embedding from base64 encoded image string
    
    Args:
        base64_string: Base64 encoded image (with or without data URL prefix)
        
    Returns:
        list: Face encoding as list of floats, or None if no face detected
    """
    try:
        # Remove data URL prefix if present
        if ',' in base64_string:
            base64_string = base64_string.split(',')[1]
        
        # Decode base64
        image_data = base64.b64decode(base64_string)

        # Resize image before saving to reduce inference time
        image = Image.open(io.BytesIO(image_data)).convert('RGB')
        image.thumbnail((MAX_DIM, MAX_DIM), Image.ANTIALIAS)

        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
            image.save(tmp_file, format='JPEG', quality=80)
            tmp_path = tmp_file.name

        try:
            # Generate embedding using DeepFace
            if MODEL is not None:
                embedding_obj = DeepFace.represent(
                    img_path=tmp_path,
                    model=MODEL,
                    enforce_detection=True
                )
            else:
                embedding_obj = DeepFace.represent(
                    img_path=tmp_path,
                    model_name="Facenet",
                    enforce_detection=True
                )

            if embedding_obj and len(embedding_obj) > 0:
                embedding = embedding_obj[0]['embedding']
                # Convert numpy array to list of floats
                if isinstance(embedding, np.ndarray):
                    return embedding.tolist()
                return list(embedding)

            return None

        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    except Exception as e:
        print(f"Error generating embedding from base64: {str(e)}")
        # Clean up temp file on error
        if 'tmp_path' in locals() and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except:
                pass
        return None


def compare_embeddings(registered_encoding, live_encoding, tolerance=0.6):
    """
    Compare two face encodings to check if they match using Euclidean distance
    
    Args:
        registered_encoding: List of floats from stored face
        live_encoding: List of floats from live capture
        tolerance: Distance threshold (lower = stricter). Default 0.6
        
    Returns:
        bool: True if faces match, False otherwise
    """
    try:
        if not registered_encoding or not live_encoding:
            return False
        
        # Convert lists to numpy arrays
        registered_array = np.array(registered_encoding)
        live_array = np.array(live_encoding)
        
        # Calculate Euclidean distance
        distance = np.linalg.norm(registered_array - live_array)
        
        # Check if distance is within tolerance
        # Note: DeepFace embeddings may have different scale than face_recognition
        # Adjust tolerance if needed (typically 0.4-0.6 works well for Facenet)
        return distance <= tolerance
    
    except Exception as e:
        print(f"Error comparing embeddings: {str(e)}")
        return False


def detect_face_in_image(image_file):
    """
    Check if a face is detected in the image using DeepFace
    
    Args:
        image_file: Django UploadedFile or file-like object
        
    Returns:
        bool: True if face detected, False otherwise
    """
    try:
        # Read image data
        if isinstance(image_file, InMemoryUploadedFile):
            image_data = image_file.read()
        else:
            image_data = image_file.read()
        
        # Resize image before saving to reduce work for face extraction
        image = Image.open(io.BytesIO(image_data)).convert('RGB')
        image.thumbnail((MAX_DIM, MAX_DIM), Image.ANTIALIAS)

        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.jpg') as tmp_file:
            image.save(tmp_file, format='JPEG', quality=80)
            tmp_path = tmp_file.name

        try:
            # Try to extract faces (this will raise exception if no face found)
            faces = DeepFace.extract_faces(
                img_path=tmp_path,
                enforce_detection=True
            )
            
            return len(faces) > 0
            
        except ValueError:
            # No face detected
            return False
        except Exception:
            return False
            
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    except Exception as e:
        print(f"Error detecting face: {str(e)}")
        # Clean up temp file on error
        if 'tmp_path' in locals() and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except:
                pass
        return False
