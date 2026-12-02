"use client"

export default function StudentDetailsError({ error, reset }: { error: Error; reset: () => void }) {
  return (
    <div>
      <h1>Error loading student details</h1>
      <p>{error.message}</p>
      <button onClick={reset}>Try Again</button>
    </div>
  )
}