"use client";

import React, { Suspense } from "react";
import { RecordPage } from "@/components/records/record-page";
import { byHref } from "@/resources";

export default function TasksPage() {
  return <Suspense fallback={null}><RecordPage resource={byHref("/tasks")!} /></Suspense>;
}
