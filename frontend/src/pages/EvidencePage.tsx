/**
 * Evidence Page - Camera, GPS, and Gallery
 */
import { useState, useEffect } from 'react';
import { ArrowLeft, Camera, MapPin, Trash2, Loader2 } from 'lucide-react';
import { CameraCapture } from '../features/evidence/CameraCapture';
import { GPSCapture } from '../features/evidence/GPSCapture';
import { apiClient } from '../api/client';

interface EvidencePageProps {
  incidentId: number;
  onBack: () => void;
  language?: string;
}

interface Evidence {
  id: number;
  evidence_type: string | null;
  latitude: number | null;
  longitude: number | null;
  captured_at: string;
  uploaded_at: string;
  file_size: number;
}

const EVIDENCE_TYPES = [
  { value: 'full_field', labelEn: 'Full Field View', labelHi: 'पूरा खेत' },
  { value: 'damage_closeup', labelEn: 'Damage Close-up', labelHi: 'नुकसान क्लोज़अप' },
  { value: 'another_angle', labelEn: 'Another Angle', labelHi: 'दूसरा कोण' },
  { value: 'surroundings', labelEn: 'Surroundings', labelHi: 'आसपास' },
];

export function EvidencePage({ incidentId, onBack, language = 'hi' }: EvidencePageProps) {
  const [showCamera, setShowCamera] = useState(false);
  const [evidence, setEvidence] = useState<Evidence[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [currentLocation, setCurrentLocation] = useState<{
    latitude: number;
    longitude: number;
    accuracy: number;
  } | null>(null);
  
  // Captured photo waiting for type selection
  const [pendingPhoto, setPendingPhoto] = useState<{
    blob: Blob;
    dataUrl: string;
  } | null>(null);
  const [selectedType, setSelectedType] = useState<string>('full_field');

  useEffect(() => {
    loadEvidence();
  }, [incidentId]);

  const loadEvidence = async () => {
    try {
      setLoading(true);
      const data = await fetch(`/api/incidents/${incidentId}/evidence`).then(r => r.json());
      setEvidence(data);
    } catch (err) {
      console.error('Failed to load evidence:', err);
    } finally {
      setLoading(false);
    }
  };

  const handlePhotoCapture = (blob: Blob, dataUrl: string) => {
    setPendingPhoto({ blob, dataUrl });
    setShowCamera(false);
  };

  const handleLocationCapture = (latitude: number, longitude: number, accuracy: number) => {
    setCurrentLocation({ latitude, longitude, accuracy });
  };

  const uploadPhoto = async () => {
    if (!pendingPhoto) return;

    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', pendingPhoto.blob, 'evidence.jpg');
      formData.append('evidence_type', selectedType);
      
      if (currentLocation) {
        formData.append('latitude', currentLocation.latitude.toString());
        formData.append('longitude', currentLocation.longitude.toString());
      }
      
      formData.append('captured_at', new Date().toISOString());

      const response = await fetch(`/api/incidents/${incidentId}/evidence`, {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        throw new Error('Upload failed');
      }

      // Reload evidence list
      await loadEvidence();
      
      // Clear pending photo
      setPendingPhoto(null);
      setSelectedType('full_field');
      
    } catch (err: any) {
      alert(`Upload failed: ${err.message}`);
    } finally {
      setUploading(false);
    }
  };

  const deleteEvidence = async (evidenceId: number) => {
    if (!confirm(language === 'hi' ? 'क्या आप इसे हटाना चाहते हैं?' : 'Delete this evidence?')) {
      return;
    }

    try {
      const response = await fetch(`/api/incidents/${incidentId}/evidence/${evidenceId}`, {
        method: 'DELETE',
      });

      if (!response.ok) {
        throw new Error('Delete failed');
      }

      await loadEvidence();
    } catch (err: any) {
      alert(`Delete failed: ${err.message}`);
    }
  };

  const getEvidenceTypeLabel = (type: string | null) => {
    if (!type) return language === 'hi' ? 'अन्य' : 'Other';
    const found = EVIDENCE_TYPES.find(t => t.value === type);
    return found ? (language === 'hi' ? found.labelHi : found.labelEn) : type;
  };

  if (showCamera) {
    return (
      <CameraCapture
        onPhotoCapture={handlePhotoCapture}
        onCancel={() => setShowCamera(false)}
      />
    );
  }

  return (
    <div className="min-h-screen bg-warm-off-white">
      {/* Header */}
      <div className="bg-white shadow-sm">
        <div className="container mx-auto px-4 py-4 flex items-center justify-between">
          <button
            onClick={onBack}
            className="flex items-center space-x-2 text-forest-green hover:text-leaf-green"
          >
            <ArrowLeft className="w-5 h-5" />
            <span>{language === 'hi' ? 'वापस' : 'Back'}</span>
          </button>
          <h1 className="text-xl font-bold text-forest-green">
            {language === 'hi' ? 'साक्ष्य संग्रह' : 'Evidence Collection'}
          </h1>
          <div className="w-20"></div> {/* Spacer */}
        </div>
      </div>

      <div className="container mx-auto px-4 py-6 max-w-6xl">
        <div className="grid lg:grid-cols-3 gap-6">
          
          {/* Left Column - Actions */}
          <div className="space-y-6">
            
            {/* Camera Button */}
            <button
              onClick={() => setShowCamera(true)}
              className="w-full bg-leaf-green text-white p-6 rounded-xl shadow-lg hover:bg-forest-green transition-all flex flex-col items-center space-y-3"
            >
              <Camera className="w-12 h-12" />
              <span className="text-lg font-semibold">
                {language === 'hi' ? 'फोटो लें' : 'Take Photo'}
              </span>
            </button>

            {/* GPS Component */}
            <GPSCapture
              onLocationCapture={handleLocationCapture}
              language={language}
            />

            {/* Evidence Count */}
            <div className="bg-white rounded-lg shadow-md p-4">
              <h3 className="font-semibold text-forest-green mb-2">
                {language === 'hi' ? 'एकत्रित साक्ष्य' : 'Evidence Collected'}
              </h3>
              <p className="text-3xl font-bold text-leaf-green">{evidence.length}</p>
              <p className="text-sm text-gray-600 mt-1">
                {language === 'hi' ? 'फोटो एकत्रित' : 'photos collected'}
              </p>
            </div>
          </div>

          {/* Right Column - Pending Photo & Gallery */}
          <div className="lg:col-span-2 space-y-6">
            
            {/* Pending Photo Upload */}
            {pendingPhoto && (
              <div className="bg-white rounded-xl shadow-lg p-6">
                <h3 className="text-lg font-semibold text-forest-green mb-4">
                  {language === 'hi' ? 'फोटो अपलोड करें' : 'Upload Photo'}
                </h3>
                
                <div className="mb-4">
                  <img
                    src={pendingPhoto.dataUrl}
                    alt="Captured"
                    className="w-full rounded-lg"
                  />
                </div>

                {/* Evidence Type Selector */}
                <div className="mb-4">
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    {language === 'hi' ? 'फोटो का प्रकार' : 'Photo Type'}
                  </label>
                  <select
                    value={selectedType}
                    onChange={(e) => setSelectedType(e.target.value)}
                    className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-leaf-green focus:border-transparent"
                  >
                    {EVIDENCE_TYPES.map((type) => (
                      <option key={type.value} value={type.value}>
                        {language === 'hi' ? type.labelHi : type.labelEn}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="flex space-x-3">
                  <button
                    onClick={() => setPendingPhoto(null)}
                    className="flex-1 bg-gray-200 text-gray-700 py-2 rounded-lg hover:bg-gray-300"
                  >
                    {language === 'hi' ? 'रद्द करें' : 'Cancel'}
                  </button>
                  <button
                    onClick={uploadPhoto}
                    disabled={uploading}
                    className="flex-1 bg-leaf-green text-white py-2 rounded-lg hover:bg-forest-green disabled:opacity-50 flex items-center justify-center space-x-2"
                  >
                    {uploading ? (
                      <>
                        <Loader2 className="w-4 h-4 animate-spin" />
                        <span>{language === 'hi' ? 'अपलोड हो रहा है...' : 'Uploading...'}</span>
                      </>
                    ) : (
                      <span>{language === 'hi' ? 'अपलोड करें' : 'Upload'}</span>
                    )}
                  </button>
                </div>
              </div>
            )}

            {/* Evidence Gallery */}
            <div className="bg-white rounded-xl shadow-lg p-6">
              <h3 className="text-lg font-semibold text-forest-green mb-4">
                {language === 'hi' ? 'फोटो गैलरी' : 'Photo Gallery'}
              </h3>

              {loading ? (
                <div className="text-center py-8">
                  <Loader2 className="w-8 h-8 text-leaf-green animate-spin mx-auto" />
                </div>
              ) : evidence.length === 0 ? (
                <div className="text-center py-8 text-gray-500">
                  <Camera className="w-12 h-12 mx-auto mb-3 opacity-30" />
                  <p>{language === 'hi' ? 'अभी तक कोई फोटो नहीं' : 'No photos yet'}</p>
                  <p className="text-sm mt-1">
                    {language === 'hi' ? 'फोटो लेना शुरू करें' : 'Start taking photos'}
                  </p>
                </div>
              ) : (
                <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                  {evidence.map((item) => (
                    <div
                      key={item.id}
                      className="relative group rounded-lg overflow-hidden border border-gray-200"
                    >
                      <img
                        src={`/api/incidents/${incidentId}/evidence/${item.id}/thumbnail`}
                        alt="Evidence"
                        className="w-full h-40 object-cover"
                      />
                      
                      {/* Overlay */}
                      <div className="absolute inset-0 bg-black bg-opacity-0 group-hover:bg-opacity-50 transition-all flex items-center justify-center">
                        <button
                          onClick={() => deleteEvidence(item.id)}
                          className="opacity-0 group-hover:opacity-100 bg-red-500 text-white p-2 rounded-full hover:bg-red-600 transition-all"
                        >
                          <Trash2 className="w-5 h-5" />
                        </button>
                      </div>

                      {/* Info */}
                      <div className="p-2 bg-white">
                        <p className="text-xs font-medium text-gray-700">
                          {getEvidenceTypeLabel(item.evidence_type)}
                        </p>
                        {item.latitude && item.longitude && (
                          <p className="text-xs text-gray-500 flex items-center">
                            <MapPin className="w-3 h-3 mr-1" />
                            GPS
                          </p>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
