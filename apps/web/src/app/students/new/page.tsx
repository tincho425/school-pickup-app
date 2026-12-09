"use client"
import { Form, FormControl, FormDescription, FormField, FormLabel, FormMessage, FormItem } from '@/components/ui/form'
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useForm } from 'react-hook-form'
import { createStudent } from '../actions';
import type { components } from "api-client"


type StudentCreate = components["schemas"]["StudentCreate"]

export default function NewStudentPage() {

  const studentSchema = z.object({
    name: z.string().min(1).max(100),
    email_address: z.string().max(100).min(2), // match the real schema's constraints
    phone_number: z.string().max(20).optional(),
    school_id: z.coerce.number().positive(),//.number().positive(),
  });

  const form = useForm({
    resolver: zodResolver(studentSchema),
    defaultValues: {
      name: '',
      email_address: '',
      phone_number: '',
      school_id: 0,
    },
  })

  const onSubmit = async (studentFormData: StudentCreate) => {
    const { error, status_code, error_code } = await createStudent(studentFormData)
    if (error) {
      if(status_code === 422 && error_code === "SCHOOL_NOT_FOUND") {
        form.setError("school_id", { type: "manual", message: "School ID does not exist. Please enter a valid school ID." })
      } else {
        console.error("Error creating student:", error)
        // i don't know how to display the error to the user yet, but we can log it for now
        form.setError("root", { type: "manual", message: "Failed to create student. Please try again." })
      }
    }
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="text-2xl font-bold">New Student</h1>
      <form onSubmit={form.handleSubmit(onSubmit)}>
        <Form {...form}>
          <FormField control={form.control} name="name" render={({ field }) => (
            <FormItem>
              <FormLabel>Full Name</FormLabel>
              <FormControl>
                <input type="text" placeholder="Enter full name" {...field} />
              </FormControl>
              <FormDescription>Enter the student's full name.</FormDescription>
              <FormMessage />
            </FormItem>
          )} />

          <FormField control={form.control} name="email_address" render={({ field }) => (
            <FormItem>
              <FormLabel>Email Address</FormLabel>
              <FormControl>
                <input type="email" placeholder="Enter email address" {...field} />
              </FormControl>
              <FormDescription>Enter the student's email address.</FormDescription>
              <FormMessage />
            </FormItem>
          )} />

          <FormField control={form.control} name="phone_number" render={({ field }) => (
            <FormItem>
              <FormLabel>Phone Number</FormLabel>
              <FormControl>
                <input type="text" placeholder="Enter phone number" {...field} />
              </FormControl>
              <FormDescription>Enter the student's phone number (optional).</FormDescription>
              <FormMessage />
            </FormItem>
          )} />

          <FormField control={form.control} name="school_id" render={({ field }) => (
            <FormItem>
              <FormLabel>School ID</FormLabel>
              <FormControl>
                <input type="number" placeholder="Enter school ID"
                  {...field}
                  value={field.value as number}
                  onChange={(e) => field.onChange(e.target.valueAsNumber)}
                />
              </FormControl>
              <FormDescription>Enter the student's school ID.</FormDescription>
              <FormMessage />
            </FormItem>
          )} />

          <p aria-live="polite" className="text-sm text-destructive">
            {form.formState.errors.root?.message}
          </p>

          <button type="submit" className="mt-4 rounded bg-blue-500 px-4 py-2 text-white hover:bg-blue-600">
            Submit
          </button>
        </Form>
      </form>
    </div>
  )
}