"use server"

import { api } from "@/lib/api";
import type { components, ApiErrorBody } from "api-client"
import { redirect } from 'next/navigation'

type StudentCreate = components["schemas"]["StudentCreate"]

export async function createStudent(data: StudentCreate) {
  const response = await api.POST("/students/", {
    body: data,
  })
  if (!response.error) {
    const studentId = response.data.id
    redirect(`/students/${studentId}`)
  }
  const errorBody = response.error as unknown as ApiErrorBody | undefined
  return { error: response.error, error_code: errorBody?.error_code, status_code: response.response?.status }
}
