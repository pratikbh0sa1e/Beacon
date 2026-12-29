import React from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ArrowRight,
  LogIn,
  ShieldCheck,
  Search,
  FileText,
  GitBranch,
  Languages,
} from "lucide-react";
import { Button } from "../ui/button";

const previewPipeline = [
  { label: "Ingestion", value: "PDF / DOCX / PPTX / OCR", icon: FileText },
  { label: "Hybrid Index", value: "pgvector HNSW + tsvector RRF", icon: Search },
  { label: "Version Graph", value: "Document families & diff tracking", icon: GitBranch },
  { label: "Access Control", value: "Role & institution scoped RBAC", icon: ShieldCheck },
];

export const HeroSection = () => {
  return (
    <section className="relative pt-28 pb-20 lg:pt-36 lg:pb-28 px-4 sm:px-6 lg:px-8 overflow-hidden border-b border-border">
      {/* Subtle architectural hairline grid with radial fade */}
      <div className="pointer-events-none absolute inset-0 hairline-grid opacity-55 [mask-image:radial-gradient(ellipse_75%_65%_at_50%_20%,black_30%,transparent_100%)]" />
      <div
        className="pointer-events-none absolute -top-24 left-1/2 -translate-x-1/2 h-[420px] w-[780px] rounded-full opacity-25 blur-3xl"
        style={{ background: "radial-gradient(circle, hsl(var(--primary) / 0.35), transparent 70%)" }}
      />

      <div className="relative z-10 max-w-7xl mx-auto grid lg:grid-cols-12 gap-12 lg:gap-10 items-center">
        {/* Left: Editorial Copy */}
        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
          className="lg:col-span-7 space-y-6"
        >
          <div className="inline-flex items-center gap-2 rounded-full border border-border bg-card px-3 py-1 text-xs shadow-subtle">
            <span className="h-1.5 w-1.5 rounded-full bg-primary" />
            <span className="font-mono text-[11px] uppercase tracking-wider text-muted-foreground">
              Ministry of Education &amp; Higher Education
            </span>
          </div>

          <h1 className="font-heading text-4xl sm:text-5xl lg:text-[3.5rem] font-semibold leading-[1.08] tracking-tight text-foreground">
            Policy intelligence built for{" "}
            <span className="gradient-text">grounded governance.</span>
          </h1>

          <p className="text-base sm:text-lg text-muted-foreground max-w-2xl leading-relaxed">
            Retrieve, compare, explain, and audit government policies, circulars,
            and amendments with source-backed AI citations, version lineage, and
            role-based access control.
          </p>

          <div className="flex flex-col sm:flex-row gap-3 pt-2">
            <Link to="/register">
              <Button size="lg" className="w-full sm:w-auto gap-2 neon-glow">
                Get started
                <ArrowRight className="h-4 w-4" />
              </Button>
            </Link>
            <Link to="/login">
              <Button size="lg" variant="outline" className="w-full sm:w-auto gap-2 bg-card">
                <LogIn className="h-4 w-4" />
                Sign in to workspace
              </Button>
            </Link>
          </div>

          <div className="pt-4 flex flex-wrap items-center gap-x-6 gap-y-2 text-xs text-muted-foreground font-mono">
            <span className="inline-flex items-center gap-1.5">
              <Languages className="h-3.5 w-3.5 text-primary" />
              Multilingual &amp; Voice Queries
            </span>
            <span className="inline-flex items-center gap-1.5">
              <ShieldCheck className="h-3.5 w-3.5 text-primary" />
              RBAC-Scoped Retrieval
            </span>
            <span className="inline-flex items-center gap-1.5">
              <FileText className="h-3.5 w-3.5 text-primary" />
              Page-Level Citations
            </span>
          </div>
        </motion.div>

        {/* Right: Structured Architecture Preview Panel */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.45, delay: 0.08, ease: [0.22, 1, 0.36, 1] }}
          className="lg:col-span-5"
        >
          <div className="surface-panel overflow-hidden shadow-elevated">
            <div className="flex items-center justify-between px-4 py-3 border-b border-border bg-secondary/50">
              <div className="flex items-center gap-2">
                <span className="h-2.5 w-2.5 rounded-full bg-border" />
                <span className="h-2.5 w-2.5 rounded-full bg-border" />
                <span className="h-2.5 w-2.5 rounded-full bg-border" />
              </div>
              <span className="font-mono text-[11px] text-muted-foreground">
                beacon.pipeline / v2
              </span>
            </div>

            <div className="p-5 space-y-3">
              {previewPipeline.map((row, idx) => {
                const Icon = row.icon;
                return (
                  <div
                    key={row.label}
                    className="flex items-center gap-3.5 p-3 rounded-md border border-border bg-background/60"
                  >
                    <div className="h-9 w-9 rounded-md bg-primary/10 border border-primary/20 flex items-center justify-center flex-shrink-0">
                      <Icon className="h-4 w-4 text-primary" />
                    </div>
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center justify-between gap-2">
                        <p className="text-sm font-medium text-foreground truncate">
                          {row.label}
                        </p>
                        <span className="font-mono text-[10px] text-muted-foreground tabular-nums">
                          0{idx + 1}
                        </span>
                      </div>
                      <p className="font-mono text-[11px] text-muted-foreground truncate mt-0.5">
                        {row.value}
                      </p>
                    </div>
                  </div>
                );
              })}

              <div className="pt-2 flex items-center justify-between border-t border-border text-[11px] font-mono text-muted-foreground">
                <span>CITATION GROUNDING</span>
                <span className="text-primary font-medium">ACTIVE</span>
              </div>
            </div>
          </div>
        </motion.div>
      </div>
    </section>
  );
};
