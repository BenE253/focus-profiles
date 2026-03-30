// App.tsx — Root component: handles auth state and routing
//
// How this works:
//   1. On mount, we check if there's an existing Supabase session (e.g. from a previous visit)
//   2. We subscribe to onAuthStateChange so any login/logout automatically re-renders the app
//   3. If the user is logged in → show TasksPage
//   4. If not → show LoginPage

import { useEffect, useState } from 'react'
import type { Session } from '@supabase/supabase-js'
import { supabase } from './lib/supabase'
import LoginPage from './pages/LoginPage'
import TasksPage from './pages/TasksPage'

export default function App() {
  // null = still loading, undefined = no session, Session object = logged in
  const [session, setSession] = useState<Session | null | undefined>(undefined)

  useEffect(() => {
    // Check for an existing session on first load
    supabase.auth.getSession().then(({ data: { session } }) => {
      setSession(session)
    })

    // Listen for login/logout events and update state automatically
    const { data: { subscription } } = supabase.auth.onAuthStateChange((_event, session) => {
      setSession(session)
    })

    // Clean up the listener when the component unmounts
    return () => subscription.unsubscribe()
  }, [])

  // Still checking for existing session — show nothing to avoid flash
  if (session === undefined) return null

  return session ? <TasksPage /> : <LoginPage />
}
