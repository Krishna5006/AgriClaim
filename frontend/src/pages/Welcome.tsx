import { useState } from 'react';
import { Leaf, Mic, Camera, Cloud, FileText, Clock } from 'lucide-react';
import { apiClient } from '../api/client';
import type { ConfigStatus } from '../types';

interface WelcomeProps {
  onDemoStart: (incidentId: number) => void;
  onNewIncident: () => void;
}

export function Welcome({ onDemoStart, onNewIncident }: WelcomeProps) {
  const [config, setConfig] = useState<ConfigStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useState(() => {
    apiClient.getConfigStatus()
      .then(setConfig)
      .catch(() => setError('Could not load configuration'));
  });

  const handleDemoClick = async () => {
    setLoading(true);
    setError(null);
    try {
      const incident = await apiClient.createDemoScenario();
      onDemoStart(incident.id);
    } catch (err) {
      setError('Failed to create demo scenario');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-warm-off-white">
      {/* Mode Indicator */}
      {config && (
        <div className={`fixed top-4 right-4 px-4 py-2 rounded-full text-sm font-medium ${
          config.mode === 'demo' 
            ? 'bg-muted-amber text-white' 
            : 'bg-leaf-green text-white'
        }`}>
          {config.mode === 'demo' ? '🎭 Demo Mode' : '✨ Live AI Mode'}
        </div>
      )}

      <div className="container mx-auto px-4 py-12 max-w-4xl">
        {/* Logo and Header */}
        <div className="text-center mb-12">
          <div className="flex justify-center mb-6">
            <div className="w-24 h-24 bg-leaf-green rounded-full flex items-center justify-center shadow-lg">
              <Leaf className="w-16 h-16 text-white" />
            </div>
          </div>
          <h1 className="text-5xl font-bold text-forest-green mb-3">
            AgriClaim
          </h1>
          <p className="text-xl text-gray-600">
            किसान सहायक | Farmer Assistant
          </p>
          <p className="text-lg text-gray-500 mt-2">
            Voice-First Crop Loss Intimation System
          </p>
        </div>

        {/* Error Display */}
        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
            {error}
          </div>
        )}

        {/* Primary Actions */}
        <div className="grid md:grid-cols-2 gap-6 mb-12">
          <button
            onClick={onNewIncident}
            className="bg-leaf-green hover:bg-forest-green text-white p-8 rounded-xl shadow-lg transition-all hover:scale-105 flex flex-col items-center space-y-4"
          >
            <Mic className="w-16 h-16" />
            <div>
              <div className="text-2xl font-bold">Report Crop Damage</div>
              <div className="text-sm opacity-90 mt-2">Start a new incident report</div>
            </div>
          </button>

          <button
            onClick={handleDemoClick}
            disabled={loading}
            className="bg-muted-amber hover:bg-amber-600 text-white p-8 rounded-xl shadow-lg transition-all hover:scale-105 flex flex-col items-center space-y-4 disabled:opacity-50"
          >
            {loading ? (
              <div className="w-16 h-16 animate-spin rounded-full border-4 border-white border-t-transparent" />
            ) : (
              <FileText className="w-16 h-16" />
            )}
            <div>
              <div className="text-2xl font-bold">Try Demo</div>
              <div className="text-sm opacity-90 mt-2">
                {loading ? 'Creating scenario...' : 'Experience full workflow'}
              </div>
            </div>
          </button>
        </div>

        {/* Features Grid */}
        <div className="bg-white rounded-xl shadow-md p-8 mb-8">
          <h2 className="text-2xl font-bold text-forest-green mb-6 text-center">
            Key Features
          </h2>
          <div className="grid md:grid-cols-3 gap-6">
            <div className="text-center">
              <div className="flex justify-center mb-3">
                <div className="w-14 h-14 bg-leaf-green/10 rounded-full flex items-center justify-center">
                  <Mic className="w-8 h-8 text-leaf-green" />
                </div>
              </div>
              <h3 className="font-semibold text-forest-green mb-2">Voice First</h3>
              <p className="text-sm text-gray-600">
                Speak naturally in Hindi or English
              </p>
            </div>

            <div className="text-center">
              <div className="flex justify-center mb-3">
                <div className="w-14 h-14 bg-leaf-green/10 rounded-full flex items-center justify-center">
                  <Camera className="w-8 h-8 text-leaf-green" />
                </div>
              </div>
              <h3 className="font-semibold text-forest-green mb-2">Photo Evidence</h3>
              <p className="text-sm text-gray-600">
                Capture damage with GPS coordinates
              </p>
            </div>

            <div className="text-center">
              <div className="flex justify-center mb-3">
                <div className="w-14 h-14 bg-leaf-green/10 rounded-full flex items-center justify-center">
                  <Cloud className="w-8 h-8 text-leaf-green" />
                </div>
              </div>
              <h3 className="font-semibold text-forest-green mb-2">Weather Data</h3>
              <p className="text-sm text-gray-600">
                Automatic weather verification
              </p>
            </div>

            <div className="text-center">
              <div className="flex justify-center mb-3">
                <div className="w-14 h-14 bg-leaf-green/10 rounded-full flex items-center justify-center">
                  <Clock className="w-8 h-8 text-leaf-green" />
                </div>
              </div>
              <h3 className="font-semibold text-forest-green mb-2">72-Hour Tracking</h3>
              <p className="text-sm text-gray-600">
                Never miss the deadline
              </p>
            </div>

            <div className="text-center">
              <div className="flex justify-center mb-3">
                <div className="w-14 h-14 bg-leaf-green/10 rounded-full flex items-center justify-center">
                  <FileText className="w-8 h-8 text-leaf-green" />
                </div>
              </div>
              <h3 className="font-semibold text-forest-green mb-2">PDF Report</h3>
              <p className="text-sm text-gray-600">
                Complete evidence package
              </p>
            </div>

            <div className="text-center">
              <div className="flex justify-center mb-3">
                <div className="w-14 h-14 bg-leaf-green/10 rounded-full flex items-center justify-center">
                  <Leaf className="w-8 h-8 text-leaf-green" />
                </div>
              </div>
              <h3 className="font-semibold text-forest-green mb-2">Farmer Friendly</h3>
              <p className="text-sm text-gray-600">
                Simple, guided process
              </p>
            </div>
          </div>
        </div>

        {/* 72-Hour Explanation */}
        <div className="bg-amber-50 border border-amber-200 rounded-xl p-6">
          <h3 className="font-bold text-amber-900 mb-3 text-lg">
            ⏰ Important: 72-Hour Reporting Window
          </h3>
          <p className="text-amber-800 text-sm leading-relaxed">
            Under PMFBY and other crop insurance schemes, farmers must report crop loss 
            within <strong>72 hours</strong> of the incident. AgriClaim helps you document 
            everything properly and track this critical deadline.
          </p>
        </div>

        {/* Footer */}
        <div className="text-center mt-12 text-sm text-gray-500">
          <p>AgriClaim is an evidence preparation tool, not an official claim submission system.</p>
          <p className="mt-2">Version 1.0.0 | Made with 🌾 for Indian farmers</p>
        </div>
      </div>
    </div>
  );
}
