import React from "react";
import { FeatureCard } from "./FeatureCard";
import {
  FileText,
  Globe,
  Mic,
  Sparkles,
  Shield,
  CheckCircle,
  Quote,
} from "lucide-react";

const features = [
  {
    icon: Sparkles,
    title: "Hybrid AI Search & Citations",
    description:
      "Combines dense semantic retrieval (pgvector HNSW) with corpus-wide full-text search (tsvector GIN) fused via Reciprocal Rank Fusion — every answer links back to exact source documents.",
    featured: true,
  },
  {
    icon: FileText,
    title: "Multi-Format Ingestion",
    description:
      "Process PDF, DOCX, PPTX, and scanned images with per-page OCR fallback and structured metadata extraction.",
  },
  {
    icon: Globe,
    title: "Multilingual Intelligence",
    description:
      "Support for English, Hindi, and regional languages with cross-lingual search across policy repositories.",
  },
  {
    icon: Mic,
    title: "Voice Queries",
    description:
      "Submit questions via audio with automatic transcription routed straight into the citation-backed RAG pipeline.",
  },
  {
    icon: Shield,
    title: "Role-Based Access Control",
    description:
      "Strict visibility boundaries for developers, ministry admins, university administrators, document officers, and students.",
  },
  {
    icon: CheckCircle,
    title: "Approval Workflows",
    description:
      "Multi-stage document review with status tracking so only vetted policies become searchable across institutions.",
  },
  {
    icon: Quote,
    title: "Verifiable Quote Grounding",
    description:
      "Policy compliance checks verify cited quotes against normalized source text and compute compliance metrics deterministically.",
    featured: true,
  },
];

export const FeaturesSection = () => {
  return (
    <section id="features" className="py-20 lg:py-24 px-4 sm:px-6 lg:px-8 border-b border-border">
      <div className="max-w-7xl mx-auto">
        <div className="max-w-2xl mb-12 space-y-3">
          <p className="section-eyebrow">Capabilities</p>
          <h2 className="font-heading text-3xl sm:text-4xl font-semibold tracking-tight text-foreground">
            Built for rigorous policy work
          </h2>
          <p className="text-base text-muted-foreground leading-relaxed">
            Every layer — from ingestion and version lineage to hybrid retrieval
            and access control — is designed for accuracy and institutional trust.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {features.map((feature, index) => (
            <FeatureCard
              key={feature.title}
              icon={feature.icon}
              title={feature.title}
              description={feature.description}
              index={index}
              delay={index * 0.04}
              featured={feature.featured}
            />
          ))}
        </div>
      </div>
    </section>
  );
};
