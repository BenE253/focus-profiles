// api.ts — Helper for making authenticated requests to the FastAPI backend
//
// Every request to our backend needs an Authorization header with the user's JWT.
// This function wraps fetch() to handle that automatically.
//
// Usage:
//   const tasks = await apiFetch('/tasks')
//   const task  = await apiFetch('/tasks', { method: 'POST', body: JSON.stringify({title: 'Buy milk'}) })

import { supabase } from './supabase'

const API_BASE = 'http://localhost:8000/api/v1'

export async function apiFetch(path: string, options: RequestInit = {}) {
  // Get the current user's session (Supabase stores it automatically after login)
  const { data: { session } } = await supabase.auth.getSession()

  if (!session) {
    throw new Error('Not authenticated')
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      // This is the JWT the backend uses to identify and authorize the user
      'Authorization': `Bearer ${session.access_token}`,
      ...options.headers,
    },
  })

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: response.statusText }))
    throw new Error(error.detail || 'API error')
  }

  // DELETE returns 204 No Content — don't try to parse JSON
  if (response.status === 204) return null

  return response.json()
}
