"use client";

import React from "react";

export function SkeletonBox({ className = "h-4 w-24" }: { className?: string }) {
  return <div className={`skeleton-shimmer rounded-md ${className}`} aria-hidden="true" />;
}

export function DashboardSkeleton() {
  return (
    <div className="space-y-5" aria-busy="true" aria-label="Loading dashboard">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="space-y-2">
          <SkeletonBox className="h-6 w-44" />
          <SkeletonBox className="h-3.5 w-64" />
        </div>
        <SkeletonBox className="h-9 w-56 rounded-lg" />
      </div>
      <div className="grid grid-cols-2 gap-3 sm:gap-4 xl:grid-cols-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="rounded-xl border border-border bg-card p-4 shadow-sm">
            <div className="flex items-center justify-between">
              <SkeletonBox className="h-3.5 w-24" />
              <SkeletonBox className="size-8 rounded-lg" />
            </div>
            <SkeletonBox className="mt-3 h-7 w-28" />
            <SkeletonBox className="mt-2 h-3 w-20" />
          </div>
        ))}
      </div>
      <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
        <div className="mb-4 flex items-center justify-between">
          <SkeletonBox className="h-4 w-36" />
          <SkeletonBox className="h-4 w-24" />
        </div>
        <SkeletonBox className="h-56 w-full rounded-lg" />
      </div>
      <div className="grid gap-4 lg:grid-cols-2">
        {Array.from({ length: 2 }).map((_, i) => (
          <div key={i} className="space-y-3 rounded-xl border border-border bg-card p-4 shadow-sm">
            <SkeletonBox className="h-4 w-36" />
            {Array.from({ length: 4 }).map((__, j) => (
              <div key={j} className="flex items-center justify-between gap-3 py-1.5">
                <SkeletonBox className="h-3.5 w-2/3" />
                <SkeletonBox className="h-3.5 w-20" />
              </div>
            ))}
          </div>
        ))}
      </div>
    </div>
  );
}

export function TablePageSkeleton() {
  return (
    <div className="space-y-4" aria-busy="true" aria-label="Loading records">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="space-y-2">
          <SkeletonBox className="h-6 w-48" />
          <SkeletonBox className="h-3.5 w-72" />
        </div>
        <SkeletonBox className="h-9 w-32 rounded-lg" />
      </div>
      <div className="overflow-hidden rounded-xl border border-border bg-card shadow-sm">
        <div className="flex flex-wrap gap-2 border-b border-border p-3">
          <SkeletonBox className="h-9 w-60 rounded-lg" />
          <SkeletonBox className="h-9 w-36 rounded-lg" />
        </div>
        <div className="divide-y divide-border p-3">
          {Array.from({ length: 7 }).map((_, i) => (
            <div key={i} className="flex items-center justify-between gap-4 py-3">
              <SkeletonBox className="h-4 w-24" />
              <SkeletonBox className="h-4 w-40" />
              <SkeletonBox className="hidden h-4 w-28 sm:block" />
              <SkeletonBox className="h-5 w-16 rounded-full" />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
