"use client"

export default function SchoolDetailsError({ error, reset }: { error: Error; reset: () => void }) {
  return (
    <div>
      <h1>Error loading school details</h1>
      <p>{error.message}</p>
      <button onClick={reset}>Try Again</button>
    </div>
  )
}