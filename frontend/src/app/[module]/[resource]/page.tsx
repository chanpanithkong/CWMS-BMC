"use client";

import React, { Suspense } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useAuth } from "@/components/auth-provider";
import { RecordPage } from "@/components/records/record-page";
import { Card } from "@/components/ui";
import { byHref } from "@/resources";

export default function ModulePage() {
  const { tr, can } = useAuth();
  const { module, resource } = useParams<{ module: string; resource: string }>();
  const found = byHref(`/${module}/${resource}`);
  if (!found || !can(found.module)) {
    return (
      <Card className="mx-auto mt-10 max-w-md p-8 text-center">
        <p className="font-semibold khmer-safe">{found ? tr("You have no right to see this page") : tr("This page does not exist")}</p>
        <Link href="/" className="mt-3 inline-block text-sm text-primary hover:underline khmer-safe">{tr("Back to the first page")}</Link>
      </Card>
    );
  }
  return <Suspense fallback={null}><RecordPage key={found.href} resource={found} /></Suspense>;
}
