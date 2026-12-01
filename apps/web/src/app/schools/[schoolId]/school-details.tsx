import { api } from "@/lib/api";
import { notFound } from "next/navigation";

export default async function SchoolDetails({ params }: { params: Promise<{ schoolId: string }> } ) {
  const { schoolId } = await params;

  const { data: school, error, response } = await api.GET("/schools/{school_id}", { 
    params: {
      path: {
        school_id: Number(schoolId),
      }
    }
  });

  if (error) {
    if (response?.status === 404) {
      notFound();
    }
    throw new Error("Failed to load school details");
  }

  return (
    <>
      <h1 className="text-3xl font-bold tracking-tight">{school?.name}</h1>
      <p>{school?.address}</p>
      <p>{school?.city}, {school?.state} {school?.zip_code}</p>
    </>
  );
}