import { Table, TableHead, TableRow } from "@/components/ui/table"

import SchoolsTable from "./schools-table"
import { Suspense } from "react"

export default function SchoolsPage() {

  return (
    <div className="container flex flex-col gap-6 py-8">
      <h1 className="text-3xl font-bold tracking-tight">Schools</h1>
      <Table>
        <thead>
          <TableRow>
            <TableHead>Name</TableHead>
            <TableHead>Address</TableHead>
            <TableHead>City</TableHead>
            <TableHead>State</TableHead>
            <TableHead>Zip Code</TableHead>
          </TableRow>
        </thead>
        <Suspense fallback={<tbody><tr><td colSpan={5}>Loading...</td></tr></tbody>}>
          <SchoolsTable />
        </Suspense>
      </Table>
    </div>
  )
}