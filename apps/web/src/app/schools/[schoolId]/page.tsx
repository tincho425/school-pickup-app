import { Suspense } from "react";
import SchoolDetails from "./school-details";

export default function SchoolPage({ params }: { params: Promise<{ schoolId: string }> } ) {
  
  return (
    <div className="container flex flex-col gap-6 py-8">
      <Suspense fallback={<div>Loading school details...</div>}>
        <SchoolDetails params={params} />
      </Suspense>
    </div>
  );
}