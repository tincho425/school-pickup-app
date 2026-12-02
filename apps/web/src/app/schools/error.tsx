"use client"

export default function SchoolsError({ error, reset }: { error: Error; reset: () => void }) {
  return (
    <div>
      <h1>Error loading schools</h1>
      <p>{error.message}</p>
      <button onClick={reset}>Try Again</button>
    </div>
  )
}