import React from "react";
import { motion } from "framer-motion";
import {
  Upload,
  FileText,
  Cloud,
  Database,
  CheckCircle,
  MessageSquare,
  Search,
  BarChart3,
  Sparkles,
  Layers,
} from "lucide-react";

const uploadFlow = [
  { icon: Upload, title: "Upload / Scrape", description: "Ingest PDF, DOCX, PPTX, or images with URL canonicalization." },
  { icon: FileText, title: "Extract & OCR", description: "Native text extraction with per-page OCR fallback for scans." },
  { icon: Cloud, title: "Store Securely", description: "Versioned cloud storage paired with PostgreSQL metadata." },
  { icon: Database, title: "Metadata & Families", description: "Structured metadata extraction and document lineage grouping." },
  { icon: CheckCircle, title: "Hybrid Indexed", description: "Contextual chunks indexed with pgvector HNSW and tsvector GIN." },
];

const queryFlow = [
  { icon: MessageSquare, title: "Ask Question", description: "Submit text or voice queries scoped to your role permissions." },
  { icon: Search, title: "RRF Retrieval", description: "Parallel semantic + full-text search merged via Reciprocal Rank Fusion." },
  { icon: Layers, title: "Family Ranking", description: "Version-aware ranking prioritizes latest active circulars." },
  { icon: BarChart3, title: "Rerank Context", description: "Gemini reranks top candidates to maximize precision." },
  { icon: Sparkles, title: "Cited Answer", description: "Streamed Markdown response with source document references." },
];

const FlowTrack = ({ icon: HeaderIcon, label, title, steps }) => (
  <div className="space-y-5">
    <div className="flex items-center gap-3">
      <div className="h-9 w-9 rounded-md bg-primary/10 border border-primary/20 flex items-center justify-center">
        <HeaderIcon className="h-4 w-4 text-primary" />
      </div>
      <div>
        <p className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground">
          {label}
        </p>
        <h3 className="font-heading text-lg font-semibold text-foreground">
          {title}
        </h3>
      </div>
    </div>

    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
      {steps.map((step, index) => {
        const Icon = step.icon;
        return (
          <motion.div
            key={step.title}
            initial={{ opacity: 0, y: 12 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-40px" }}
            transition={{ duration: 0.25, delay: index * 0.05 }}
            className="surface-panel p-4 flex flex-col gap-3 relative"
          >
            <div className="flex items-center justify-between">
              <div className="h-8 w-8 rounded-md bg-secondary border border-border flex items-center justify-center">
                <Icon className="h-4 w-4 text-primary" />
              </div>
              <span className="font-mono text-[11px] font-medium text-muted-foreground tabular-nums">
                {String(index + 1).padStart(2, "0")}
              </span>
            </div>
            <div>
              <h4 className="font-heading text-sm font-semibold text-foreground mb-1">
                {step.title}
              </h4>
              <p className="text-xs text-muted-foreground leading-relaxed">
                {step.description}
              </p>
            </div>
          </motion.div>
        );
      })}
    </div>
  </div>
);

export const SystemFlowSection = () => {
  return (
    <section
      id="workflow"
      className="py-20 lg:py-24 px-4 sm:px-6 lg:px-8 bg-secondary/35 border-b border-border"
    >
      <div className="max-w-7xl mx-auto space-y-14">
        <div className="max-w-2xl space-y-3">
          <p className="section-eyebrow">Architecture</p>
          <h2 className="font-heading text-3xl sm:text-4xl font-semibold tracking-tight text-foreground">
            From raw PDF to cited policy answer
          </h2>
          <p className="text-base text-muted-foreground leading-relaxed">
            Two transparent pipelines keep ingested documents fresh and answers
            verifiable.
          </p>
        </div>

        <div className="space-y-12">
          <FlowTrack
            icon={Upload}
            label="Pipeline 01"
            title="Ingestion & Indexing"
            steps={uploadFlow}
          />
          <FlowTrack
            icon={MessageSquare}
            label="Pipeline 02"
            title="Hybrid Retrieval & Generation"
            steps={queryFlow}
          />
        </div>
      </div>
    </section>
  );
};
