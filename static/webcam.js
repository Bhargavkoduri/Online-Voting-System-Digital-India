/**
 * Webcam utility for face registration and verification
 * Handles camera access and video streaming
 */

let stream = null;
let videoElement = null;

/**
 * Initialize webcam and start video stream
 */
function initWebcam() {
    videoElement = document.getElementById('video');
    
    if (!videoElement) {
        console.error('Video element not found');
        return;
    }

    // Request camera access
    navigator.mediaDevices.getUserMedia({
        video: {
            width: { ideal: 640 },
            height: { ideal: 480 },
            facingMode: 'user' // Use front-facing camera
        },
        audio: false
    })
    .then(function(mediaStream) {
        stream = mediaStream;
        videoElement.srcObject = stream;
        videoElement.play();
        
        console.log('Webcam initialized successfully');
    })
    .catch(function(error) {
        console.error('Error accessing webcam:', error);
        showWebcamError(error);
    });
}

/**
 * Stop webcam stream
 */
function stopWebcam() {
    if (stream) {
        stream.getTracks().forEach(function(track) {
            track.stop();
        });
        stream = null;
    }
    
    if (videoElement) {
        videoElement.srcObject = null;
    }
    
    console.log('Webcam stopped');
}

/**
 * Show error message for webcam access issues
 */
function showWebcamError(error) {
    const statusMessage = document.getElementById('statusMessage');
    
    if (!statusMessage) {
        // Fallback: alert if status message element not found
        alert('Error accessing webcam: ' + error.message);
        return;
    }
    
    let errorMessage = 'Unable to access webcam. ';
    
    if (error.name === 'NotAllowedError' || error.name === 'PermissionDeniedError') {
        errorMessage += 'Please allow camera access and refresh the page.';
    } else if (error.name === 'NotFoundError' || error.name === 'DevicesNotFoundError') {
        errorMessage += 'No camera found. Please connect a camera and refresh the page.';
    } else if (error.name === 'NotReadableError' || error.name === 'TrackStartError') {
        errorMessage += 'Camera is being used by another application. Please close it and refresh.';
    } else {
        errorMessage += error.message || 'Please check your camera settings and try again.';
    }
    
    statusMessage.textContent = errorMessage;
    statusMessage.className = 'status-message error';
    statusMessage.style.display = 'block';
}

/**
 * Check if webcam is available
 */
function isWebcamAvailable() {
    return !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
}

// Check webcam support on load
if (typeof window !== 'undefined') {
    window.addEventListener('DOMContentLoaded', function() {
        if (!isWebcamAvailable()) {
            console.error('Webcam API not supported in this browser');
            const statusMessage = document.getElementById('statusMessage');
            if (statusMessage) {
                statusMessage.textContent = 'Your browser does not support webcam access. Please use a modern browser like Chrome, Firefox, or Edge.';
                statusMessage.className = 'status-message error';
                statusMessage.style.display = 'block';
            }
        }
    });
}

// Export functions for use in other scripts
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        initWebcam,
        stopWebcam,
        isWebcamAvailable
    };
}

