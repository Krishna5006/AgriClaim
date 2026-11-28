/**
 * GPS Capture Component for getting location coordinates
 */
import { useState } from 'react';
import { MapPin, Loader2, AlertCircle, Check } from 'lucide-react';

interface GPSCaptureProps {
  onLocationCapture: (latitude: number, longitude: number, accuracy: number) => void;
  language?: string;
}

export function GPSCapture({ onLocationCapture, language = 'hi' }: GPSCaptureProps) {
  const [state, setState] = useState<'idle' | 'requesting' | 'success' | 'error'>('idle');
  const [location, setLocation] = useState<{
    latitude: number;
    longitude: number;
    accuracy: number;
  } | null>(null);
  const [error, setError] = useState<string | null>(null);

  const captureLocation = () => {
    if (!('geolocation' in navigator)) {
      setError(language === 'hi' ? 'आपका उपकरण GPS का समर्थन नहीं करता' : 'Your device does not support GPS');
      setState('error');
      return;
    }

    setState('requesting');
    setError(null);

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const coords = {
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
          accuracy: position.coords.accuracy
        };
        
        setLocation(coords);
        setState('success');
        onLocationCapture(coords.latitude, coords.longitude, coords.accuracy);
      },
      (err) => {
        console.error('GPS error:', err);
        
        let errorMessage = language === 'hi' ? 'स्थान प्राप्त करने में विफल' : 'Failed to get location';
        
        if (err.code === 1) { // PERMISSION_DENIED
          errorMessage = language === 'hi' 
            ? 'स्थान अनुमति अस्वीकृत। कृपया सेटिंग में अनुमति दें।'
            : 'Location permission denied. Please allow in settings.';
        } else if (err.code === 2) { // POSITION_UNAVAILABLE
          errorMessage = language === 'hi' 
            ? 'स्थान उपलब्ध नहीं है। कृपया फिर से कोशिश करें।'
            : 'Location unavailable. Please try again.';
        } else if (err.code === 3) { // TIMEOUT
          errorMessage = language === 'hi' 
            ? 'समय सीमा समाप्त। कृपया फिर से कोशिश करें।'
            : 'Request timeout. Please try again.';
        }
        
        setError(errorMessage);
        setState('error');
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 0
      }
    );
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-center space-x-3 mb-4">
        <MapPin className="w-6 h-6 text-leaf-green" />
        <h3 className="text-lg font-semibold text-forest-green">
          {language === 'hi' ? 'GPS स्थान' : 'GPS Location'}
        </h3>
      </div>

      {/* Idle State */}
      {state === 'idle' && (
        <div>
          <p className="text-sm text-gray-600 mb-4">
            {language === 'hi'
              ? 'अपने खेत का स्थान पकड़ने के लिए GPS का उपयोग करें'
              : 'Use GPS to capture your field location'}
          </p>
          <button
            onClick={captureLocation}
            className="w-full bg-leaf-green text-white py-3 rounded-lg hover:bg-forest-green flex items-center justify-center space-x-2"
          >
            <MapPin className="w-5 h-5" />
            <span>{language === 'hi' ? 'स्थान प्राप्त करें' : 'Get Location'}</span>
          </button>
        </div>
      )}

      {/* Requesting State */}
      {state === 'requesting' && (
        <div className="text-center py-4">
          <Loader2 className="w-12 h-12 text-leaf-green animate-spin mx-auto mb-3" />
          <p className="text-gray-600">
            {language === 'hi' ? 'स्थान प्राप्त कर रहे हैं...' : 'Getting location...'}
          </p>
        </div>
      )}

      {/* Success State */}
      {state === 'success' && location && (
        <div>
          <div className="bg-green-50 border border-green-200 rounded-lg p-4 mb-4">
            <div className="flex items-center space-x-2 mb-2">
              <Check className="w-5 h-5 text-green-600" />
              <span className="font-semibold text-green-900">
                {language === 'hi' ? 'स्थान प्राप्त हुआ' : 'Location Captured'}
              </span>
            </div>
            <div className="text-sm text-green-800 space-y-1">
              <p>
                <span className="font-medium">{language === 'hi' ? 'अक्षांश:' : 'Latitude:'}</span>{' '}
                {location.latitude.toFixed(6)}
              </p>
              <p>
                <span className="font-medium">{language === 'hi' ? 'देशांतर:' : 'Longitude:'}</span>{' '}
                {location.longitude.toFixed(6)}
              </p>
              <p>
                <span className="font-medium">{language === 'hi' ? 'सटीकता:' : 'Accuracy:'}</span>{' '}
                ±{Math.round(location.accuracy)}m
              </p>
            </div>
          </div>

          <button
            onClick={captureLocation}
            className="w-full bg-gray-200 text-gray-700 py-2 rounded-lg hover:bg-gray-300"
          >
            {language === 'hi' ? 'फिर से प्राप्त करें' : 'Capture Again'}
          </button>
        </div>
      )}

      {/* Error State */}
      {state === 'error' && (
        <div>
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-4">
            <div className="flex items-start space-x-2">
              <AlertCircle className="w-5 h-5 text-red-600 mt-0.5" />
              <div>
                <p className="font-semibold text-red-900 mb-1">
                  {language === 'hi' ? 'GPS त्रुटि' : 'GPS Error'}
                </p>
                <p className="text-sm text-red-700">{error}</p>
              </div>
            </div>
          </div>

          <button
            onClick={captureLocation}
            className="w-full bg-leaf-green text-white py-3 rounded-lg hover:bg-forest-green"
          >
            {language === 'hi' ? 'फिर से कोशिश करें' : 'Try Again'}
          </button>
        </div>
      )}

      {/* Optional Manual Entry Note */}
      <div className="mt-4 text-xs text-gray-500 text-center">
        {language === 'hi'
          ? 'GPS उपलब्ध नहीं है? आप मैन्युअल रूप से गांव/जिला भर सकते हैं'
          : 'GPS not available? You can manually enter village/district'}
      </div>
    </div>
  );
}
