import { api } from "@/lib/api";
import { TableRow } from "@/components/ui/table";

import { notFound } from "next/navigation";

export default async function SchoolsTable() {
  const { data: schools, error } = await api.GET("/schools/", {
    params: {
      query: {
        limit: 100,
        offset: 0
      }
    }
  });

  if (error) {
    notFound();
  }

  return (
    <tbody>
      {
        schools?.map((school) => (
          <TableRow key={school.id}>
            <td><a href={`/schools/${school.id}`}>{school.name}</a></td>
            <td>{school.address}</td>
            <td>{school.city}</td>
            <td>{school.state}</td>
            <td>{school.zip_code}</td>
          </TableRow>
        ))
      }
    </tbody>
  );
}