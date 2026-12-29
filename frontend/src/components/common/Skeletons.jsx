import React from "react";
import { motion } from "framer-motion";
import { Skeleton } from "../ui/skeleton";

const staggerContainer = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.045 },
  },
};

const fadeItem = {
  hidden: { opacity: 0, y: 6 },
  show: {
    opacity: 1,
    y: 0,
    transition: { duration: 0.22, ease: [0.22, 1, 0.36, 1] },
  },
};

/** Grid or list skeleton matching DocumentExplorerPage & BookmarksPage */
export const CardGridSkeleton = ({ count = 6, mode = "grid" }) => {
  if (mode === "list") {
    return (
      <motion.div
        variants={staggerContainer}
        initial="hidden"
        animate="show"
        role="status"
        aria-label="Loading documents"
        className="surface-panel divide-y divide-border overflow-hidden"
      >
        {Array.from({ length: count }).map((_, i) => (
          <motion.div
            key={i}
            variants={fadeItem}
            className="p-4 flex items-center justify-between gap-4"
          >
            <div className="flex items-center gap-3.5 flex-1 min-w-0">
              <Skeleton className="h-10 w-10 rounded-md flex-shrink-0" />
              <div className="space-y-2 flex-1 min-w-0">
                <Skeleton className="h-4 w-2/5 max-w-xs" />
                <Skeleton className="h-3 w-1/4 max-w-[180px]" />
              </div>
            </div>
            <div className="hidden sm:flex items-center gap-2">
              <Skeleton className="h-6 w-20 rounded-full" />
              <Skeleton className="h-8 w-8 rounded-md" />
              <Skeleton className="h-8 w-8 rounded-md" />
            </div>
          </motion.div>
        ))}
        <span className="sr-only">Loading...</span>
      </motion.div>
    );
  }

  return (
    <motion.div
      variants={staggerContainer}
      initial="hidden"
      animate="show"
      role="status"
      aria-label="Loading documents"
      className="grid gap-5 md:grid-cols-2 lg:grid-cols-3"
    >
      {Array.from({ length: count }).map((_, i) => (
        <motion.div
          key={i}
          variants={fadeItem}
          className="surface-panel p-5 flex flex-col gap-4"
        >
          <div className="flex items-start justify-between gap-3">
            <Skeleton className="h-10 w-10 rounded-md" />
            <Skeleton className="h-5 w-16 rounded-full" />
          </div>
          <div className="space-y-2">
            <Skeleton className="h-5 w-4/5" />
            <Skeleton className="h-3.5 w-full" />
            <Skeleton className="h-3.5 w-2/3" />
          </div>
          <div className="flex items-center gap-2 pt-2 border-t border-border">
            <Skeleton className="h-5 w-14 rounded-full" />
            <Skeleton className="h-5 w-20 rounded-full" />
          </div>
          <div className="flex items-center justify-between pt-1">
            <Skeleton className="h-8 w-20 rounded-md" />
            <div className="flex gap-1.5">
              <Skeleton className="h-8 w-8 rounded-md" />
              <Skeleton className="h-8 w-8 rounded-md" />
            </div>
          </div>
        </motion.div>
      ))}
      <span className="sr-only">Loading...</span>
    </motion.div>
  );
};

/** Skeleton matching DocumentDetailPage */
export const DocumentDetailSkeleton = () => (
  <motion.div
    variants={staggerContainer}
    initial="hidden"
    animate="show"
    role="status"
    aria-label="Loading document details"
    className="space-y-6"
  >
    <motion.div variants={fadeItem} className="space-y-3 pb-5 border-b border-border">
      <Skeleton className="h-4 w-28" />
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="space-y-2 flex-1">
          <Skeleton className="h-8 w-2/3 max-w-lg" />
          <Skeleton className="h-4 w-1/3 max-w-xs" />
        </div>
        <div className="flex gap-2">
          <Skeleton className="h-9 w-24 rounded-md" />
          <Skeleton className="h-9 w-28 rounded-md" />
        </div>
      </div>
    </motion.div>

    <div className="grid gap-6 lg:grid-cols-3">
      <motion.div variants={fadeItem} className="surface-panel p-6 lg:col-span-2 space-y-4">
        <Skeleton className="h-5 w-40" />
        <div className="space-y-2.5 pt-2">
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-11/12" />
          <Skeleton className="h-4 w-4/5" />
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-3/4" />
        </div>
        <Skeleton className="h-64 w-full rounded-md mt-4" />
      </motion.div>

      <motion.div variants={fadeItem} className="space-y-4">
        <div className="surface-panel p-5 space-y-4">
          <Skeleton className="h-5 w-32" />
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="flex justify-between items-center gap-3">
              <Skeleton className="h-3.5 w-24" />
              <Skeleton className="h-4 w-28" />
            </div>
          ))}
        </div>
        <div className="surface-panel p-5 space-y-3">
          <Skeleton className="h-5 w-28" />
          <div className="flex flex-wrap gap-2">
            <Skeleton className="h-6 w-16 rounded-full" />
            <Skeleton className="h-6 w-20 rounded-full" />
            <Skeleton className="h-6 w-14 rounded-full" />
          </div>
        </div>
      </motion.div>
    </div>
    <span className="sr-only">Loading document details...</span>
  </motion.div>
);

/** Table + optional header/stats skeleton matching admin management & approval pages */
export const TablePageSkeleton = ({ rows = 6, cols = 4, showStats = false, showHeader = true }) => (
  <motion.div
    variants={staggerContainer}
    initial="hidden"
    animate="show"
    role="status"
    aria-label="Loading records"
    className="space-y-6"
  >
    {showHeader && (
      <motion.div variants={fadeItem} className="space-y-2 pb-5 border-b border-border">
        <Skeleton className="h-7 w-56" />
        <Skeleton className="h-4 w-80 max-w-full" />
      </motion.div>
    )}

    {showStats && (
      <motion.div variants={fadeItem} className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="surface-panel p-5 space-y-3">
            <div className="flex justify-between items-center">
              <Skeleton className="h-9 w-9 rounded-md" />
              <Skeleton className="h-4 w-12" />
            </div>
            <Skeleton className="h-7 w-16" />
            <Skeleton className="h-3 w-24" />
          </div>
        ))}
      </motion.div>
    )}

    <motion.div variants={fadeItem} className="surface-panel overflow-hidden">
      <div className="p-4 border-b border-border flex flex-col sm:flex-row gap-3 justify-between">
        <Skeleton className="h-9 w-full sm:w-64 rounded-md" />
        <Skeleton className="h-9 w-28 rounded-md" />
      </div>
      <div className="divide-y divide-border">
        {Array.from({ length: rows }).map((_, r) => (
          <div key={r} className="px-5 py-3.5 flex items-center justify-between gap-4">
            <div className="flex items-center gap-3 flex-1 min-w-0">
              <Skeleton className="h-8 w-8 rounded-full flex-shrink-0" />
              <div className="space-y-1.5 flex-1 min-w-0">
                <Skeleton className="h-4 w-2/5 max-w-[240px]" />
                <Skeleton className="h-3 w-1/4 max-w-[160px]" />
              </div>
            </div>
            {Array.from({ length: Math.max(1, cols - 2) }).map((_, c) => (
              <Skeleton key={c} className="hidden md:block h-5 w-20 rounded-full" />
            ))}
            <Skeleton className="h-8 w-16 rounded-md flex-shrink-0" />
          </div>
        ))}
      </div>
    </motion.div>
    <span className="sr-only">Loading...</span>
  </motion.div>
);

/** Analytics & System Health KPI + charts skeleton */
export const AnalyticsSkeleton = () => (
  <motion.div
    variants={staggerContainer}
    initial="hidden"
    animate="show"
    role="status"
    aria-label="Loading analytics"
    className="space-y-6"
  >
    <motion.div variants={fadeItem} className="space-y-2 pb-5 border-b border-border">
      <Skeleton className="h-7 w-48" />
      <Skeleton className="h-4 w-72 max-w-full" />
    </motion.div>

    <motion.div variants={fadeItem} className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {Array.from({ length: 4 }).map((_, i) => (
        <div key={i} className="surface-panel p-5 space-y-3">
          <div className="flex items-center justify-between">
            <Skeleton className="h-9 w-9 rounded-md" />
            <Skeleton className="h-4 w-10" />
          </div>
          <Skeleton className="h-3 w-24" />
          <Skeleton className="h-8 w-20" />
        </div>
      ))}
    </motion.div>

    <div className="grid gap-5 lg:grid-cols-2">
      {[0, 1].map((i) => (
        <motion.div key={i} variants={fadeItem} className="surface-panel p-6 space-y-4">
          <div className="space-y-1.5">
            <Skeleton className="h-5 w-40" />
            <Skeleton className="h-3.5 w-56" />
          </div>
          <div className="space-y-3 pt-2">
            {Array.from({ length: 4 }).map((_, j) => (
              <div key={j} className="space-y-1.5">
                <div className="flex justify-between">
                  <Skeleton className="h-3.5 w-28" />
                  <Skeleton className="h-3.5 w-10" />
                </div>
                <Skeleton className="h-2.5 w-full rounded-full" />
              </div>
            ))}
          </div>
        </motion.div>
      ))}
    </div>
    <span className="sr-only">Loading analytics...</span>
  </motion.div>
);

/** Inline card list skeleton (for tabs/modals/approvals sections) */
export const CardListSkeleton = ({ count = 3 }) => (
  <motion.div
    variants={staggerContainer}
    initial="hidden"
    animate="show"
    role="status"
    aria-label="Loading items"
    className="space-y-3"
  >
    {Array.from({ length: count }).map((_, i) => (
      <motion.div
        key={i}
        variants={fadeItem}
        className="surface-panel p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4"
      >
        <div className="flex items-start gap-3 flex-1 min-w-0">
          <Skeleton className="h-10 w-10 rounded-md flex-shrink-0" />
          <div className="space-y-2 flex-1 min-w-0">
            <Skeleton className="h-4 w-3/5 max-w-sm" />
            <Skeleton className="h-3 w-2/5 max-w-xs" />
          </div>
        </div>
        <div className="flex gap-2 flex-shrink-0">
          <Skeleton className="h-8 w-20 rounded-md" />
          <Skeleton className="h-8 w-20 rounded-md" />
        </div>
      </motion.div>
    ))}
    <span className="sr-only">Loading...</span>
  </motion.div>
);
