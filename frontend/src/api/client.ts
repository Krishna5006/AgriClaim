/**
 * API client for backend communication
 */

const API_BASE = '/api';

export interface HealthResponse {
  status: string;
  mode: string;
  app_env: string;
}

export interface ConfigStatus {
  mode: string;
  live_ai_available: boolean;
  speech_available: boolean;
  weather_available: boolean;
  report_generation_available: boolean;
}

export interface Incident {
  id: number;
  created_at: string;
  updated_at: string;
  farmer_name?: string;
  contact?: string;
  state?: string;
  district?: string;
  block?: string;
  village?: string;
  crop?: string;
  season?: string;
  incident_type?: string;
  incident_datetime?: string;
  reported_area?: number;
  damage_description?: string;
  latitude?: number;
  longitude?: number;
  location_accuracy?: number;
  workflow_status: string;
}

export interface TranscriptionResponse {
  transcript: string;
  language?: string;
  confidence?: number;
  provider: string;
  is_demo: boolean;
  conversation_id: number;
}

export interface ConversationResponse {
  incident_id: number;
  extraction_result: any;
  next_question?: string;
  conversation_id: number;
}

class APIClient {
  async getHealth(): Promise<HealthResponse> {
    const response = await fetch(`${API_BASE}/health`);
    if (!response.ok) throw new Error('Health check failed');
    return response.json();
  }

  async getConfigStatus(): Promise<ConfigStatus> {
    const response = await fetch(`${API_BASE}/config/status`);
    if (!response.ok) throw new Error('Config status check failed');
    return response.json();
  }

  async createIncident(data: Partial<Incident>): Promise<Incident> {
    const response = await fetch(`${API_BASE}/incidents/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to create incident');
    return response.json();
  }

  async getIncidents(): Promise<Incident[]> {
    const response = await fetch(`${API_BASE}/incidents/`);
    if (!response.ok) throw new Error('Failed to fetch incidents');
    return response.json();
  }

  async getIncident(id: number): Promise<Incident> {
    const response = await fetch(`${API_BASE}/incidents/${id}`);
    if (!response.ok) throw new Error('Failed to fetch incident');
    return response.json();
  }

  async updateIncident(id: number, data: Partial<Incident>): Promise<Incident> {
    const response = await fetch(`${API_BASE}/incidents/${id}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error('Failed to update incident');
    return response.json();
  }

  async transcribeAudio(
    incidentId: number,
    audioBlob: Blob,
    language: string = 'hi'
  ): Promise<TranscriptionResponse> {
    const formData = new FormData();
    formData.append('file', audioBlob, 'recording.webm');
    formData.append('language', language);

    const response = await fetch(`${API_BASE}/incidents/${incidentId}/transcribe`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) throw new Error('Transcription failed');
    return response.json();
  }

  async processConversation(
    incidentId: number,
    transcript: string,
    language: string = 'hi'
  ): Promise<ConversationResponse> {
    const response = await fetch(`${API_BASE}/incidents/${incidentId}/conversation`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ transcript, language }),
    });

    if (!response.ok) throw new Error('Conversation processing failed');
    return response.json();
  }

  async createDemoScenario(): Promise<Incident> {
    const response = await fetch(`${API_BASE}/demo/scenario`, {
      method: 'POST',
    });
    if (!response.ok) throw new Error('Failed to create demo scenario');
    return response.json();
  }
}

export const apiClient = new APIClient();
