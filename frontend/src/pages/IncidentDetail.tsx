/**
 * Incident Detail Page - Shows incident info and voice interface
 */
import { useState, useEffect } from 'react';
import { ArrowLeft, CheckCircle, AlertCircle, Calendar, MapPin, Sprout } from 'lucide-react';
import { VoiceAssistant } from '../features/voice/VoiceAssistant';
import { apiClient } from '../api/client';
import type { Incident } from '../types';

interface IncidentDetailProps {
  incidentId: number;
  onBack: () => void;
  onNavigateToEvidence: () => void;
}

export function IncidentDetail({ incidentId, onBack, onNavigateToEvidence }: IncidentDetailProps) {
  const [incident, setIncident] = useState<Incident | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [language, setLanguage] = useState<string>('hi');

  useEffect(() => {
    loadIncident();
  }, [incidentId]);

  const loadIncident = async () => {
    try {
      setLoading(true);
      const data = await apiClient.getIncident(incidentId);
      setIncident(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load incident');
    } finally {
      setLoading(false);
    }
  };

  const handleTranscriptReceived = (transcript: string, conversationId: number) => {
    console.log('Transcript received:', transcript);
    // Reload incident to get updated data
    loadIncident();
  };

  const handleExtractionComplete = (extraction: any) => {
    console.log('Extraction complete:', extraction);
    // Reload incident to see updated fields
    loadIncident();
  };

  const getCompletionPercentage = (): number => {
    if (!incident) return 0;
    
    const fields = [
      incident.incident_type,
      incident.crop,
      incident.district || incident.village,
      incident.incident_datetime,
      incident.damage_description,
    ];
    
    const completed = fields.filter(f => f !== null && f !== undefined && f !== '').length;
    return Math.round((completed / fields.length) * 100);
  };

  const getMissingFields = (): string[] => {
    if (!incident) return [];
    
    const missing: string[] = [];
    if (!incident.incident_type) missing.push('Incident Type');
    if (!incident.crop) missing.push('Crop');
    if (!incident.district && !incident.village) missing.push('Location');
    if (!incident.incident_datetime) missing.push('Date & Time');
    if (!incident.damage_description) missing.push('Description');
    
    return missing;
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-warm-off-white flex items-center justify-center">
        <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-leaf-green"></div>
      </div>
    );
  }

  if (error || !incident) {
    return (
      <div className="min-h-screen bg-warm-off-white flex items-center justify-center p-4">
        <div className="bg-white rounded-lg shadow-md p-6 max-w-md">
          <div className="text-red-600 mb-4">
            <AlertCircle className="w-12 h-12 mx-auto mb-2" />
            <p className="text-center">{error || 'Incident not found'}</p>
          </div>
          <button
            onClick={onBack}
            className="w-full bg-leaf-green text-white py-2 rounded-lg hover:bg-forest-green"
          >
            Back to Home
          </button>
        </div>
      </div>
    );
  }

  const completionPercentage = getCompletionPercentage();
  const missingFields = getMissingFields();

  return (
    <div className="min-h-screen bg-warm-off-white">
      {/* Header */}
      <div className="bg-white shadow-sm">
        <div className="container mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <button
              onClick={onBack}
              className="flex items-center space-x-2 text-forest-green hover:text-leaf-green"
            >
              <ArrowLeft className="w-5 h-5" />
              <span>Back</span>
            </button>
            
            {/* Language Toggle */}
            <div className="flex space-x-2">
              <button
                onClick={() => setLanguage('hi')}
                className={`px-4 py-1 rounded ${
                  language === 'hi'
                    ? 'bg-leaf-green text-white'
                    : 'bg-gray-200 text-gray-700'
                }`}
              >
                हिन्दी
              </button>
              <button
                onClick={() => setLanguage('en')}
                className={`px-4 py-1 rounded ${
                  language === 'en'
                    ? 'bg-leaf-green text-white'
                    : 'bg-gray-200 text-gray-700'
                }`}
              >
                English
              </button>
            </div>
          </div>
        </div>
      </div>

      <div className="container mx-auto px-4 py-8 max-w-6xl">
        <div className="grid lg:grid-cols-3 gap-8">
          
          {/* Left Column - Voice Assistant */}
          <div className="lg:col-span-2">
            <VoiceAssistant
              incidentId={incidentId}
              onTranscriptReceived={handleTranscriptReceived}
              onExtractionComplete={handleExtractionComplete}
              language={language}
            />
          </div>

          {/* Right Column - Incident Summary */}
          <div className="space-y-6">
            
            {/* Incident ID Card */}
            <div className="bg-white rounded-lg shadow-md p-4">
              <h3 className="font-semibold text-forest-green mb-2">Incident Details</h3>
              <div className="text-sm text-gray-600">
                <p>ID: #{incident.id}</p>
                <p>Status: {incident.workflow_status}</p>
                <p className="text-xs mt-2">
                  Created: {new Date(incident.created_at).toLocaleString()}
                </p>
              </div>
            </div>

            {/* Completion Progress */}
            <div className="bg-white rounded-lg shadow-md p-4">
              <div className="flex items-center justify-between mb-2">
                <h3 className="font-semibold text-forest-green">Progress</h3>
                <span className="text-2xl font-bold text-leaf-green">
                  {completionPercentage}%
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2 mb-3">
                <div
                  className="bg-leaf-green h-2 rounded-full transition-all"
                  style={{ width: `${completionPercentage}%` }}
                ></div>
              </div>
              
              {missingFields.length > 0 && (
                <div className="text-sm">
                  <p className="text-gray-600 mb-1">Missing:</p>
                  <ul className="text-xs text-amber-700 space-y-1">
                    {missingFields.map((field, idx) => (
                      <li key={idx}>• {field}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>

            {/* Extracted Information */}
            <div className="bg-white rounded-lg shadow-md p-4">
              <h3 className="font-semibold text-forest-green mb-3">Extracted Info</h3>
              <div className="space-y-3 text-sm">
                
                {incident.incident_type && (
                  <div className="flex items-start space-x-2">
                    <AlertCircle className="w-4 h-4 text-leaf-green mt-0.5" />
                    <div>
                      <p className="text-xs text-gray-500">Type</p>
                      <p className="font-medium text-gray-800 capitalize">
                        {incident.incident_type.replace('_', ' ')}
                      </p>
                    </div>
                  </div>
                )}

                {incident.crop && (
                  <div className="flex items-start space-x-2">
                    <Sprout className="w-4 h-4 text-leaf-green mt-0.5" />
                    <div>
                      <p className="text-xs text-gray-500">Crop</p>
                      <p className="font-medium text-gray-800 capitalize">
                        {incident.crop}
                      </p>
                    </div>
                  </div>
                )}

                {(incident.district || incident.village) && (
                  <div className="flex items-start space-x-2">
                    <MapPin className="w-4 h-4 text-leaf-green mt-0.5" />
                    <div>
                      <p className="text-xs text-gray-500">Location</p>
                      <p className="font-medium text-gray-800">
                        {incident.village && `${incident.village}, `}
                        {incident.district}
                        {incident.state && `, ${incident.state}`}
                      </p>
                    </div>
                  </div>
                )}

                {incident.incident_datetime && (
                  <div className="flex items-start space-x-2">
                    <Calendar className="w-4 h-4 text-leaf-green mt-0.5" />
                    <div>
                      <p className="text-xs text-gray-500">Date & Time</p>
                      <p className="font-medium text-gray-800">
                        {new Date(incident.incident_datetime).toLocaleString()}
                      </p>
                    </div>
                  </div>
                )}

                {incident.reported_area && (
                  <div>
                    <p className="text-xs text-gray-500">Affected Area</p>
                    <p className="font-medium text-gray-800">
                      {incident.reported_area} acres
                    </p>
                  </div>
                )}

                {incident.damage_description && (
                  <div>
                    <p className="text-xs text-gray-500">Description</p>
                    <p className="text-xs text-gray-700 italic">
                      "{incident.damage_description.substring(0, 100)}
                      {incident.damage_description.length > 100 ? '...' : ''}"
                    </p>
                  </div>
                )}
              </div>
            </div>

            {/* Next Steps */}
            {completionPercentage === 100 && (
              <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                <div className="flex items-center space-x-2 mb-2">
                  <CheckCircle className="w-5 h-5 text-green-600" />
                  <h3 className="font-semibold text-green-900">Ready!</h3>
                </div>
                <p className="text-sm text-green-800 mb-3">
                  All basic information collected. Next steps:
                </p>
                <ul className="text-xs text-green-700 space-y-1 mb-3">
                  <li>• Add photo evidence</li>
                  <li>• Capture GPS location</li>
                  <li>• Get weather data</li>
                  <li>• Generate PDF report</li>
                </ul>
                <button
                  onClick={onNavigateToEvidence}
                  className="w-full bg-leaf-green text-white py-2 rounded-lg hover:bg-forest-green"
                >
                  Continue to Evidence →
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
