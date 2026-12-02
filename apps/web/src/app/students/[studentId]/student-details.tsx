import { api } from "@/lib/api";
import { notFound } from "next/navigation"

export default async function StudentDetails({ params }: { params: Promise<{ studentId: string }> } ) {
  const { studentId } = await params;

  const { data: student, error, response } = await api.GET("/students/{id}", {
    params: {
      path: {
        id: Number(studentId)
      }
    }
  })

  if (error) {
    if (response?.status === 404) {
      notFound()
    }
    throw new Error("Failed to fetch student details")
  }

  return (
    <div>
      <h1>Student Details</h1>
      <p>Name: {student.name}</p>
      <p>Email: {student.email_address}</p>
      <p>Phone: {student.phone_number}</p>
    </div>
  )

}