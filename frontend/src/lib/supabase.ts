import { createClient } from '@supabase/supabase-js';

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL as string;
const supabasePublishableKey = import.meta.env.VITE_SUPABASE_PUBLISHABLE_KEY as string;

if (!supabaseUrl || !supabasePublishableKey) {
  console.warn('[MMX Supabase] Missing VITE_SUPABASE_URL or VITE_SUPABASE_PUBLISHABLE_KEY in .env');
}

export const supabase = createClient(
  supabaseUrl || 'https://umnvmwembvlyvdnuvhod.supabase.co',
  supabasePublishableKey || ''
);

export interface SupabaseProfile {
  id: string;
  email: string;
  full_name: string;
  role: 'patient' | 'physiotherapist';
  patient_id: string | null;
  created_at?: string;
}
