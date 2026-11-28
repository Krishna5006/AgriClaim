/**
 * Camera Capture Component for taking evidence photos
 */
import { useState, useRef, useEffect } from 'react';
import { Camera, X, RotateCcw, Check, Loader2 } from 'lucide-react';

interface CameraCaptureProps {
  onPhotoCapture: (photoBlob: Blob, photoDataUrl: string) => void;
  onCancel: () => void;
}

export function CameraCapture({ onPhotoCapture, onCancel }: CameraCaptureProps) {
  const [cameraState, setCameraState] = useState<'requesting' | 'active' | 'captured' | 'error'>('requesting');
  const [error, setError] = useState<string | null>(null);
  const [capturedPhoto, setCapturedPhoto] = useState<string | null>(null);
  const [photoBlob, setPhotoBlob] = useState<Blob | null>(null);

  const videoRef = useRef<HTMLVideoElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    startCamera();
    
    return () => {
      stopCamera();
    };
  }, []);

  const startCamera = async () => {
    try {
      setCameraState('requesting');
      setError(null);

      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: 'environment', // Rear camera on mobile
          width: { ideal: 1920 },
          height: { ideal: 1080 }
        }
      });

      streamRef.current = stream;

      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await videoRef.current.play();
        setCameraState('active');
      }
    } catch (err: any) {
      console.error('Camera error:', err);
      
      let errorMessage = 'Failed to access camera';
      if (err.name === 'NotAllowedError') {
        errorMessage = 'Camera permission denied. Please allow camera access.';
      } else if (err.name === 'NotFoundError') {
        errorMessage = 'No camera found on this device.';
      } else if (err.name === 'NotReadableError') {
        errorMessage = 'Camera is already in use by another application.';
      }
      
      setError(errorMessage);
      setCameraState('error');
    }
  };

  const stopCamera = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(track => track.stop());
      streamRef.current = null;
    }
  };

  const capturePhoto = () => {
    if (!videoRef.current || !canvasRef.current) return;

    const video = videoRef.current;
    const canvas = canvasRef.current;

    // Set canvas size to video size
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    // Draw video frame to canvas
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    // Convert to blob
    canvas.toBlob((blob) => {
      if (!blob) {
        setError('Failed to capture photo');
        return;
      }

      // Convert to data URL for preview
      const dataUrl = canvas.toDataURL('image/jpeg', 0.9);
      
      setCapturedPhoto(dataUrl);
      setPhotoBlob(blob);
      setCameraState('captured');
      
      // Stop camera stream
      stopCamera();
    }, 'image/jpeg', 0.9);
  };

  const retake = () => {
    setCapturedPhoto(null);
    setPhotoBlob(null);
    startCamera();
  };

  const confirm = () => {
    if (photoBlob && capturedPhoto) {
      onPhotoCapture(photoBlob, capturedPhoto);
    }
  };

  const handleCancel = () => {
    stopCamera();
    onCancel();
  };

  return (
    <div className="fixed inset-0 bg-black z-50 flex flex-col">
      {/* Header */}
      <div className="bg-gray-900 text-white p-4 flex items-center justify-between">
        <h2 className="text-lg font-semibold">Capture Evidence Photo</h2>
        <button
          onClick={handleCancel}
          className="p-2 hover:bg-gray-800 rounded-full"
        >
          <X className="w-6 h-6" />
        </button>
      </div>

      {/* Camera View / Preview */}
      <div className="flex-1 relative bg-black flex items-center justify-center">
        {/* Video stream */}
        {(cameraState === 'requesting' || cameraState === 'active') && (
          <>
            <video
              ref={videoRef}
              className="max-w-full max-h-full object-contain"
              autoPlay
              playsInline
              muted
            />
            
            {cameraState === 'requesting' && (
              <div className="absolute inset-0 flex items-center justify-center bg-black bg-opacity-50">
                <div className="text-center text-white">
                  <Loader2 className="w-12 h-12 animate-spin mx-auto mb-2" />
                  <p>Requesting camera access...</p>
                </div>
              </div>
            )}
          </>
        )}

        {/* Captured photo preview */}
        {cameraState === 'captured' && capturedPhoto && (
          <img
            src={capturedPhoto}
            alt="Captured"
            className="max-w-full max-h-full object-contain"
          />
        )}

        {/* Error state */}
        {cameraState === 'error' && (
          <div className="text-center text-white p-6">
            <Camera className="w-16 h-16 mx-auto mb-4 opacity-50" />
            <p className="text-lg mb-2">Camera Error</p>
            <p className="text-sm opacity-75">{error}</p>
            <button
              onClick={startCamera}
              className="mt-6 bg-leaf-green text-white px-6 py-2 rounded-lg hover:bg-forest-green"
            >
              Try Again
            </button>
          </div>
        )}

        {/* Hidden canvas for capture */}
        <canvas ref={canvasRef} className="hidden" />
      </div>

      {/* Controls */}
      {cameraState === 'active' && (
        <div className="bg-gray-900 p-6 flex justify-center">
          <button
            onClick={capturePhoto}
            className="w-20 h-20 bg-white rounded-full border-4 border-leaf-green hover:scale-110 transition-transform flex items-center justify-center"
          >
            <div className="w-16 h-16 bg-leaf-green rounded-full"></div>
          </button>
        </div>
      )}

      {cameraState === 'captured' && (
        <div className="bg-gray-900 p-6 flex justify-center space-x-4">
          <button
            onClick={retake}
            className="flex items-center space-x-2 bg-gray-700 text-white px-6 py-3 rounded-lg hover:bg-gray-600"
          >
            <RotateCcw className="w-5 h-5" />
            <span>Retake</span>
          </button>
          <button
            onClick={confirm}
            className="flex items-center space-x-2 bg-leaf-green text-white px-6 py-3 rounded-lg hover:bg-forest-green"
          >
            <Check className="w-5 h-5" />
            <span>Use Photo</span>
          </button>
        </div>
      )}
    </div>
  );
}
