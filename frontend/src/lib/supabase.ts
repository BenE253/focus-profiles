// supabase.ts — Supabase client for the frontend
//
// This is the browser-side Supabase client. It handles:
//   - Auth (sign up, log in, log out, session management)
//   - Exposing the current session's JWT so we can send it to our FastAPI backend
//
// import { supabase } from '@/lib/supabase' anywhere you need it.

import { createClient } from '@supabase/supabase-js'

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL as string
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY as string

if (!supabaseUrl || !supabaseAnonKey) {
  throw new Error('Missing Supabase env vars. Check frontend/.env')
}

export const supabase = createClient(supabaseUrl, supabaseAnonKey)
