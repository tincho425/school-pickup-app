import { Suspense } from "react";
import StudentDetails from "./student-details";

export default function StudentPage({ params }: { params: Promise<{ studentId: string }> }) {
  return (
    <div>
      <Suspense fallback={<div>Loading student details...</div>}>
        <StudentDetails params={params} />
      </Suspense>
    </div>
  )
}