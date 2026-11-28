import React, { useState, useEffect } from 'react';

interface ChecklistItem {
  id: string;
  label: string;
  description: string;
  required: boolean;
  completed: boolean;
}

interface ChecklistProps {
  incidentId: number;
}

export const Checklist: React.FC<ChecklistProps> = ({ incidentId }) => {
  const [items, setItems] = useState<ChecklistItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch checklist status
  useEffect(() => {
    const fetchChecklist = async () => {
      try {
        setLoading(true);
        
        // Fetch incident details
        const incidentResponse = await fetch(`/api/incidents/${incidentId}`);
        if (!incidentResponse.ok) {
          throw new Error('Failed to fetch incident details');
        }
        const incident = await incidentResponse.json();

        // Fetch evidence for this incident
        const evidenceResponse = await fetch(`/api/incidents/${incidentId}/evidence`);
        const evidence = evidenceResponse.ok ? await evidenceResponse.json() : [];

        // Count evidence by type
        const photoCount = evidence.filter((e: any) => e.evidence_type === 'photo').length;
        const videoCount = evidence.filter((e: any) => e.evidence_type === 'video').length;
        const documentCount = evidence.filter((e: any) => e.evidence_type === 'document').length;

        // Build checklist
        const checklist: ChecklistItem[] = [
          {
            id: 'basic_info',
            label: 'Basic Information',
            description: 'Farmer details, location, and crop information',
            required: true,
            completed: !!(
              incident.farmer_name &&
              incident.farmer_phone &&
              incident.location_name &&
              incident.crop_type
            ),
          },
          {
            id: 'incident_details',
            label: 'Incident Details',
            description: 'What happened, when, and damage description',
            required: true,
            completed: !!(
              incident.incident_type &&
              incident.incident_date &&
              incident.damage_description
            ),
          },
          {
            id: 'location',
            label: 'GPS Coordinates',
            description: 'Accurate location of the damaged field',
            required: true,
            completed: !!(incident.latitude && incident.longitude),
          },
          {
            id: 'photos',
            label: 'Field Photos',
            description: 'At least 3 photos showing crop damage from different angles',
            required: true,
            completed: photoCount >= 3,
          },
          {
            id: 'wide_shot',
            label: 'Wide-Angle Photo',
            description: 'Overview photo showing extent of damage',
            required: true,
            completed: photoCount >= 1, // We'll assume at least 1 photo is wide angle
          },
          {
            id: 'close_up',
            label: 'Close-Up Photos',
            description: 'Detailed photos showing specific damage to plants',
            required: true,
            completed: photoCount >= 2,
          },
          {
            id: 'video',
            label: 'Field Video (Optional)',
            description: 'Walk-through video of the damaged area',
            required: false,
            completed: videoCount >= 1,
          },
          {
            id: 'weather',
            label: 'Weather Data',
            description: 'Historical weather information for incident date',
            required: false,
            completed: false, // Will be checked via weather API call
          },
          {
            id: 'documents',
            label: 'Supporting Documents (Optional)',
            description: 'Land records, previous season photos, etc.',
            required: false,
            completed: documentCount >= 1,
          },
        ];

        // Check weather data separately
        try {
          const weatherResponse = await fetch(`/api/incidents/${incidentId}/weather`);
          if (weatherResponse.ok) {
            const weatherData = await weatherResponse.json();
            const weatherItem = checklist.find(item => item.id === 'weather');
            if (weatherItem && weatherData.data_status === 'available') {
              weatherItem.completed = true;
            }
          }
        } catch (err) {
          console.warn('Could not fetch weather data for checklist');
        }

        setItems(checklist);
        setError(null);
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Unknown error');
      } finally {
        setLoading(false);
      }
    };

    fetchChecklist();
  }, [incidentId]);

  const calculateProgress = (): {
    completed: number;
    required: number;
    total: number;
    percentage: number;
    isComplete: boolean;
  } => {
    const completed = items.filter(item => item.completed).length;
    const required = items.filter(item => item.required).length;
    const requiredCompleted = items.filter(item => item.required && item.completed).length;
    const total = items.length;
    const percentage = total > 0 ? Math.round((completed / total) * 100) : 0;
    const isComplete = requiredCompleted === required;

    return { completed, required: requiredCompleted, total, percentage, isComplete };
  };

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow-md p-6 animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/3 mb-4"></div>
        <div className="space-y-3">
          {[1, 2, 3, 4, 5].map(i => (
            <div key={i} className="h-12 bg-gray-200 rounded"></div>
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-400 rounded-lg p-6">
        <p className="text-red-800 font-medium">⚠️ Error loading checklist</p>
        <p className="text-red-600 text-sm mt-1">{error}</p>
      </div>
    );
  }

  const progress = calculateProgress();

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden">
      {/* Header */}
      <div className="bg-gradient-to-r from-green-600 to-green-700 p-6 text-white">
        <h3 className="text-xl font-bold mb-2">Evidence Checklist</h3>
        <p className="text-sm opacity-90 mb-4">
          Complete all required items before submitting your claim
        </p>

        {/* Progress Bar */}
        <div className="bg-green-800 rounded-full h-3 overflow-hidden">
          <div
            className="bg-white h-full transition-all duration-500 ease-out"
            style={{ width: `${progress.percentage}%` }}
          />
        </div>
        <div className="flex justify-between text-xs mt-2 opacity-90">
          <span>
            {progress.completed} of {progress.total} completed
          </span>
          <span>{progress.percentage}%</span>
        </div>
      </div>

      {/* Checklist Items */}
      <div className="p-6 space-y-3">
        {items.map((item) => (
          <div
            key={item.id}
            className={`border rounded-lg p-4 transition-all ${
              item.completed
                ? 'border-green-400 bg-green-50'
                : item.required
                ? 'border-red-300 bg-red-50'
                : 'border-gray-300 bg-white'
            }`}
          >
            <div className="flex items-start gap-3">
              {/* Checkbox */}
              <div className="flex-shrink-0 mt-0.5">
                {item.completed ? (
                  <div className="w-6 h-6 rounded-full bg-green-600 flex items-center justify-center">
                    <svg
                      className="w-4 h-4 text-white"
                      fill="none"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth="2"
                      viewBox="0 0 24 24"
                      stroke="currentColor"
                    >
                      <path d="M5 13l4 4L19 7" />
                    </svg>
                  </div>
                ) : (
                  <div
                    className={`w-6 h-6 rounded-full border-2 ${
                      item.required
                        ? 'border-red-400 bg-white'
                        : 'border-gray-300 bg-white'
                    }`}
                  />
                )}
              </div>

              {/* Content */}
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 mb-1">
                  <h4
                    className={`font-semibold ${
                      item.completed ? 'text-green-900' : 'text-gray-900'
                    }`}
                  >
                    {item.label}
                  </h4>
                  {item.required && !item.completed && (
                    <span className="text-xs font-medium text-red-600 bg-red-100 px-2 py-0.5 rounded">
                      Required
                    </span>
                  )}
                  {!item.required && (
                    <span className="text-xs font-medium text-gray-500 bg-gray-100 px-2 py-0.5 rounded">
                      Optional
                    </span>
                  )}
                </div>
                <p
                  className={`text-sm ${
                    item.completed ? 'text-green-700' : 'text-gray-600'
                  }`}
                >
                  {item.description}
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Footer */}
      <div className="bg-gray-50 px-6 py-4 border-t border-gray-200">
        {progress.isComplete ? (
          <div className="flex items-center gap-2 text-green-700">
            <svg
              className="w-5 h-5"
              fill="currentColor"
              viewBox="0 0 20 20"
            >
              <path
                fillRule="evenodd"
                d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                clipRule="evenodd"
              />
            </svg>
            <span className="font-medium">
              All required items completed! Ready to generate report.
            </span>
          </div>
        ) : (
          <div className="flex items-center gap-2 text-amber-700">
            <svg
              className="w-5 h-5"
              fill="currentColor"
              viewBox="0 0 20 20"
            >
              <path
                fillRule="evenodd"
                d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                clipRule="evenodd"
              />
            </svg>
            <span className="font-medium">
              {items.filter(item => item.required && !item.completed).length} required
              item(s) remaining
            </span>
          </div>
        )}
      </div>
    </div>
  );
};

export default Checklist;
