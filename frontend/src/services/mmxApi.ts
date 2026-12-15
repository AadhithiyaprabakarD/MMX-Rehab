/**
 * MMX Kinematics Lab – REST API Client
 * Connects frontend telemetry and video stream to the FastAPI backend.
 */

import { supabase } from '../lib/supabase';

const isLocalBrowserHost =
  typeof window !== 'undefined' &&
  (window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1');

const API_BASE_URL = isLocalBrowserHost
  ? import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'
  : '/api';

export interface HealthResponse {
  status: string;
  model_exists: boolean;
  active_sessions: number;
}

export interface ExercisesResponse {
  single_joint: string[];
  multi_joint: string[];
}

export interface CreateSessionRequest {
  exercise: string;
  measurement_mode?: '2d' | '3d' | 'auto';
  min_visibility?: number;
  alpha?: number;
}

export interface CreateSessionResponse {
  session_id: string;
  exercise: string;
  status: string;
}

export interface PoseLandmark {
  x: number;
  y: number;
  z: number;
  visibility: number;
}

export interface JointMeasurement {
  angle: number | null;
  raw_angle?: number | null;
  method?: string | null;
  confidence?: number;
  valid?: boolean;
  filtered?: boolean;
  view?: string | null;
}

export interface FrameTelemetryResponse {
  joint?: string;
  exercise?: string;
  raw_angle?: number | null;
  filtered_angle?: number | null;
  neutral_angle?: number | null;
  deviation?: number | null;
  rom?: number | null;
  repetitions: number;
  state: 'WAIT_START' | 'MOVING_TO_TARGET' | 'TARGET_CONFIRMED' | 'RETURNING_TO_START' | 'REP_CONFIRMED' | string;
  target_reached: boolean;
  direction?: 'increasing' | 'decreasing' | string;
  quality_valid: boolean;
  quality_reason?: string | null;
  measurement_change?: number | null;
  valid: boolean;
  mmx_valid?: boolean;
  processing_time_ms?: number;
  landmarks?: PoseLandmark[] | null;
  world_landmarks?: PoseLandmark[] | null;
  joints?: Record<string, JointMeasurement>;
  reason?: string | null;
}

export interface SessionReportPayload {
  exercise: string;
  joint: string;
  start_time?: string;
  end_time?: string;
  duration_seconds: number;
  repetitions: number;
  rom: number;
  target_reached: boolean;
  feedback?: string;
  session_source?: 'live_webcam' | 'synthetic_demo' | 'legacy' | string;
  idempotency_key?: string;
  patient_id?: string;
  pain_level?: number | null;
  stopped_for_pain?: boolean;
}

export interface SavedSessionReport extends SessionReportPayload {
  id: number;
}

export interface AuthUser {
  id: number;
  username: string;
  full_name: string;
  role: 'patient' | 'physiotherapist';
  patient_id: string | null;
  is_active: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: AuthUser;
}

export interface PrescriptionPayload {
  patient_id: string;
  exercise_id: string;
  target_angle: number;
  target_reps: number;
  sets: number;
  tempo_seconds: number;
  tolerance?: number;
}

export interface SavedPrescription extends PrescriptionPayload {
  id: number;
  updated_by: string;
  updated_at: string;
}

const AUTH_TOKEN_KEY = 'mmx_auth_token';

class MMXApiClient {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl.replace(/\/+$/, '');
  }

  getStoredToken(): string | null {
    if (typeof window === 'undefined') return null;
    try {
      return window.localStorage.getItem(AUTH_TOKEN_KEY);
    } catch {
      return null;
    }
  }

  setStoredToken(token: string | null): void {
    if (typeof window === 'undefined') return;
    try {
      if (token) {
        window.localStorage.setItem(AUTH_TOKEN_KEY, token);
      } else {
        window.localStorage.removeItem(AUTH_TOKEN_KEY);
      }
    } catch {
      // ignore storage errors
    }
  }

  private async authHeadersAsync(extra: Record<string, string> = {}): Promise<Record<string, string>> {
    try {
      const { data } = await supabase.auth.getSession();
      const sbToken = data.session?.access_token;
      if (sbToken) {
        return { ...extra, Authorization: `Bearer ${sbToken}` };
      }
    } catch {
      // fall back to stored token
    }
    return this.authHeaders(extra);
  }

  async login(username: string, password: string): Promise<AuthResponse> {
    const res = await fetch(`${this.baseUrl}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ username, password }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Login failed: HTTP ${res.status}`);
    }
    const data: AuthResponse = await res.json();
    this.setStoredToken(data.access_token);
    return data;
  }

  async requestEmailVerification(username: string): Promise<{
    status: string;
    email: string;
    expires_in_seconds: number;
    delivered: boolean;
    mode: string;
    dev_code?: string;
  }> {
    const res = await fetch(`${this.baseUrl}/auth/request-verification`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
      body: JSON.stringify({ username }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Verification failed: HTTP ${res.status}`);
    }
    return res.json();
  }

  async register(
    username: string,
    full_name: string,
    password: string,
    verification_code: string,
    role: 'patient' | 'physiotherapist' = 'patient'
  ): Promise<AuthResponse> {
    const res = await fetch(`${this.baseUrl}/auth/register`, {
      method: 'POST',
      headers: this.authHeaders({ 'Content-Type': 'application/json', Accept: 'application/json' }),
      body: JSON.stringify({ username, full_name, password, verification_code, role }),
    });
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Registration failed: HTTP ${res.status}`);
    }
    const data: AuthResponse = await res.json();
    this.setStoredToken(data.access_token);
    return data;
  }

  async getMe(): Promise<{ user: AuthUser }> {
    const res = await fetch(`${this.baseUrl}/auth/me`, {
      headers: this.authHeaders({ Accept: 'application/json' }),
    });
    if (!res.ok) {
      if (res.status === 401) {
        this.setStoredToken(null);
      }
      throw new Error(`Session verification failed: HTTP ${res.status}`);
    }
    return res.json();
  }

  private authHeaders(extra: Record<string, string> = {}): Record<string, string> {
    const token = this.getStoredToken();
    return token ? { ...extra, Authorization: `Bearer ${token}` } : extra;
  }

  async getPatients(): Promise<{ count: number; patients: AuthUser[] }> {
    const { data: sb } = await supabase.auth.getSession();
    if (sb.session?.user) {
      const { data, error } = await supabase
        .from('profiles')
        .select('id, email, full_name, role, patient_id, created_at')
        .eq('role', 'patient')
        .order('created_at', { ascending: true });
      if (error) throw new Error(error.message);
      const patients: AuthUser[] = (data || []).map((row, idx) => ({
        id: idx + 1,
        username: row.email,
        full_name: row.full_name,
        role: row.role,
        patient_id: row.patient_id,
        is_active: true,
        created_at: row.created_at,
      }));
      return { count: patients.length, patients };
    }

    const headers = await this.authHeadersAsync({ Accept: 'application/json' });
    const res = await fetch(`${this.baseUrl}/patients`, {
      headers,
    });
    if (!res.ok) {
      throw new Error(`Failed to fetch patients: HTTP ${res.status}`);
    }
    return res.json();
  }

  logout(): void {
    this.setStoredToken(null);
  }

  async checkHealth(): Promise<HealthResponse> {
    const res = await fetch(`${this.baseUrl}/health`, {
      method: 'GET',
      headers: { Accept: 'application/json' },
    });
    if (!res.ok) {
      throw new Error(`Health check failed: HTTP ${res.status}`);
    }
    return res.json();
  }

  async getExercises(): Promise<ExercisesResponse> {
    const res = await fetch(`${this.baseUrl}/exercises`, {
      method: 'GET',
      headers: { Accept: 'application/json' },
    });
    if (!res.ok) {
      throw new Error(`Failed to fetch exercises: HTTP ${res.status}`);
    }
    return res.json();
  }

  async createSession(req: CreateSessionRequest): Promise<CreateSessionResponse> {
    const res = await fetch(`${this.baseUrl}/sessions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
      },
      body: JSON.stringify({
        exercise: req.exercise,
        measurement_mode: req.measurement_mode || '3d',
        min_visibility: req.min_visibility ?? 0.6,
        alpha: req.alpha ?? 0.1,
      }),
    });
    if (!res.ok) {
      const err = await res.text();
      throw new Error(`Failed to create session: HTTP ${res.status} - ${err}`);
    }
    return res.json();
  }

  async getSessionStatus(sessionId: string): Promise<Record<string, unknown>> {
    const res = await fetch(`${this.baseUrl}/sessions/${sessionId}`, {
      method: 'GET',
      headers: { Accept: 'application/json' },
    });
    if (!res.ok) {
      throw new Error(`Failed to fetch session: HTTP ${res.status}`);
    }
    return res.json();
  }

  async resetSession(sessionId: string): Promise<{ session_id: string; status: string }> {
    const res = await fetch(`${this.baseUrl}/sessions/${sessionId}/reset`, {
      method: 'POST',
      headers: { Accept: 'application/json' },
    });
    if (!res.ok) {
      throw new Error(`Failed to reset session: HTTP ${res.status}`);
    }
    return res.json();
  }

  async sendFrame(sessionId: string, imageBlob: Blob): Promise<FrameTelemetryResponse> {
    const formData = new FormData();
    formData.append('file', imageBlob, 'frame.jpg');

    const res = await fetch(`${this.baseUrl}/sessions/${sessionId}/frame`, {
      method: 'POST',
      body: formData,
    });
    if (!res.ok) {
      const err = await res.text();
      throw new Error(`Failed to process frame: HTTP ${res.status} - ${err}`);
    }
    return res.json();
  }

  async deleteSession(sessionId: string): Promise<{ session_id: string; status: string }> {
    const res = await fetch(`${this.baseUrl}/sessions/${sessionId}`, {
      method: 'DELETE',
      headers: { Accept: 'application/json' },
    });
    if (!res.ok) {
      throw new Error(`Failed to delete session: HTTP ${res.status}`);
    }
    return res.json();
  }

  async saveReport(payload: SessionReportPayload): Promise<{ id: number; status: string; report: SavedSessionReport }> {
    if (payload.session_source === 'synthetic_demo') {
      throw new Error('Synthetic demo sessions cannot be persisted as clinical patient reports.');
    }

    const { data: sb } = await supabase.auth.getSession();
    if (sb.session?.user) {
      const uid = sb.session.user.id;
      if (payload.idempotency_key) {
        const { data: existing } = await supabase
          .from('rehab_sessions')
          .select('*')
          .eq('idempotency_key', payload.idempotency_key)
          .maybeSingle();
        if (existing) {
          return { id: existing.id, status: 'saved', report: existing as SavedSessionReport };
        }
      }

      const insertRow = {
        user_id: uid,
        patient_id: payload.patient_id || `pt-${uid.replace(/-/g, '').slice(0, 8)}`,
        exercise: payload.exercise,
        joint: payload.joint,
        start_time: payload.start_time || null,
        end_time: payload.end_time || new Date().toISOString(),
        duration_seconds: payload.duration_seconds,
        repetitions: payload.repetitions,
        rom: payload.rom,
        target_reached: payload.target_reached,
        feedback: payload.feedback || null,
        session_source: payload.session_source || 'live_webcam',
        idempotency_key: payload.idempotency_key || null,
        pain_level: payload.pain_level ?? null,
        stopped_for_pain: Boolean(payload.stopped_for_pain),
      };

      const { data, error } = await supabase
        .from('rehab_sessions')
        .insert(insertRow)
        .select('*')
        .single();
      if (error) {
        throw new Error(`Supabase save failed: ${error.message}`);
      }
      return { id: data.id, status: 'saved', report: data as SavedSessionReport };
    }

    const headers = await this.authHeadersAsync({ 'Content-Type': 'application/json', Accept: 'application/json' });
    const res = await fetch(`${this.baseUrl}/reports`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      throw new Error(`Failed to save report: HTTP ${res.status}`);
    }
    return res.json();
  }

  async getReports(): Promise<{ count: number; reports: SavedSessionReport[] }> {
    const { data: sb } = await supabase.auth.getSession();
    if (sb.session?.user) {
      const { data, error } = await supabase
        .from('rehab_sessions')
        .select('*')
        .order('id', { ascending: false });
      if (error) {
        throw new Error(`Supabase reports fetch failed: ${error.message}`);
      }
      const reports = (data || []) as SavedSessionReport[];
      return { count: reports.length, reports };
    }

    const headers = await this.authHeadersAsync({ Accept: 'application/json' });
    const res = await fetch(`${this.baseUrl}/reports`, {
      headers,
    });
    if (!res.ok) {
      throw new Error(`Failed to fetch reports: HTTP ${res.status}`);
    }
    return res.json();
  }

  async getPrescriptions(patientId?: string): Promise<{ count: number; prescriptions: SavedPrescription[] }> {
    const { data: sb } = await supabase.auth.getSession();
    if (sb.session?.user) {
      let query = supabase
        .from('prescriptions')
        .select('*')
        .order('id', { ascending: false });
      if (patientId) {
        query = query.eq('patient_id', patientId);
      }
      const { data, error } = await query;
      if (error) {
        throw new Error(`Supabase prescriptions fetch failed: ${error.message}`);
      }
      const prescriptions = (data || []) as SavedPrescription[];
      return { count: prescriptions.length, prescriptions };
    }

    const q = patientId ? `?patient_id=${encodeURIComponent(patientId)}` : '';
    const headers = await this.authHeadersAsync({ Accept: 'application/json' });
    const res = await fetch(`${this.baseUrl}/prescriptions${q}`, {
      headers,
    });
    if (!res.ok) {
      throw new Error(`Failed to fetch prescriptions: HTTP ${res.status}`);
    }
    return res.json();
  }

  async savePrescription(
    payload: PrescriptionPayload,
    role: 'patient' | 'physiotherapist' = 'physiotherapist'
  ): Promise<{ id: number; status: string; prescription: SavedPrescription }> {
    const { data: sb } = await supabase.auth.getSession();
    if (sb.session?.user) {
      const { data, error } = await supabase
        .from('prescriptions')
        .insert({
          patient_id: payload.patient_id,
          exercise_id: payload.exercise_id,
          target_angle: payload.target_angle,
          target_reps: payload.target_reps,
          sets: payload.sets,
          tempo_seconds: payload.tempo_seconds,
          tolerance: payload.tolerance ?? 5.0,
          updated_by: sb.session.user.id,
          updated_at: new Date().toISOString(),
        })
        .select('*')
        .single();
      if (error) {
        throw new Error(`Supabase prescription save failed: ${error.message}`);
      }
      return { id: data.id, status: 'saved', prescription: data as SavedPrescription };
    }

    const headers = await this.authHeadersAsync({
      'Content-Type': 'application/json',
      Accept: 'application/json',
      'x-mmx-role': role,
    });
    const res = await fetch(`${this.baseUrl}/prescriptions`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      throw new Error(`Failed to save prescription: HTTP ${res.status}`);
    }
    return res.json();
  }
}

export const mmxApi = new MMXApiClient();
