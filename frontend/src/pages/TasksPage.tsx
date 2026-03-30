// TasksPage.tsx — Main task list (placeholder for now)
//
// This is where the bulk of Phase 1 will live:
//   - Focus Profile switcher (horizontal pill row)
//   - Task list grouped into Next Actions / Waiting For
//   - FAB to open quick-add modal
//
// For now it just confirms you're logged in and shows a sign-out button.

import { supabase } from '../lib/supabase'

export default function TasksPage() {
  async function handleSignOut() {
    await supabase.auth.signOut()
    // App.tsx will detect the session change and redirect to login
  }

  return (
    <div className="min-h-screen flex flex-col items-center justify-center px-6">
      <h1 className="text-2xl font-bold text-gray-900 mb-2">You're in! 🎉</h1>
      <p className="text-gray-500 text-sm mb-8 text-center">
        Auth is working. Task list coming next.
      </p>
      <button
        onClick={handleSignOut}
        className="text-sm text-[#534AB7] font-medium"
      >
        Sign out
      </button>
    </div>
  )
}
