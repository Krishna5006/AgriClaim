/**
 * Shared TypeScript types
 */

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

export interface ConfigStatus {
  mode: 'demo' | 'live';
  live_ai_available: boolean;
  speech_available: boolean;
  weather_available: boolean;
  report_generation_available: boolean;
}

export type RecordingState =
  | 'idle'
  | 'requesting_permission'
  | 'recording'
  | 'processing'
  | 'error';

export interface TranscriptionResult {
  transcript: string;
  language?: string;
  confidence?: number;
  provider: string;
  is_demo: boolean;
}

export interface ExtractionResult {
  incident_type?: string;
  incident_date?: string;
  incident_time?: string;
  crop_name?: string;
  location?: string;
  district?: string;
  state?: string;
  village?: string;
  affected_area?: number;
  damage_description?: string;
  missing_fields: string[];
  next_question?: string;
  extraction_confidence?: number;
}
