import React from "react";
import { AudienceCard } from "./AudienceCard";
import {
  Building2,
  GraduationCap,
  School,
  Search,
  BookMarked,
} from "lucide-react";

const audiences = [
  {
    icon: Building2,
    title: "Ministry of Education (MoE)",
    description:
      "Centralized policy governance and cross-institutional oversight with version lineage and analytics.",
  },
  {
    icon: GraduationCap,
    title: "Higher Education Bodies",
    description:
      "AICTE, UGC, and statutory councils managing circulars, guidelines, and multi-stage approvals.",
  },
  {
    icon: School,
    title: "University Administrators",
    description:
      "Institution-scoped document repositories with granular RBAC and dedicated approval queues.",
  },
  {
    icon: Search,
    title: "Researchers & Faculty",
    description:
      "Rapid hybrid search across acts and amendments with verifiable citations and comparison tools.",
  },
  {
    icon: BookMarked,
    title: "Students",
    description:
      "Clear access to approved public and institutional policies with multilingual and voice queries.",
  },
];

export const TargetAudienceSection = () => {
  return (
    <section
      id="ecosystem"
      className="py-20 lg:py-24 px-4 sm:px-6 lg:px-8 bg-secondary/35 border-b border-border"
    >
      <div className="max-w-7xl mx-auto">
        <div className="max-w-2xl mb-12 space-y-3">
          <p className="section-eyebrow">Ecosystem</p>
          <h2 className="font-heading text-3xl sm:text-4xl font-semibold tracking-tight text-foreground">
            Designed for the education governance hierarchy
          </h2>
          <p className="text-base text-muted-foreground leading-relaxed">
            Every role sees the exact tools, documents, and approval workflows
            aligned with their mandate.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {audiences.map((audience, index) => (
            <AudienceCard
              key={audience.title}
              icon={audience.icon}
              title={audience.title}
              description={audience.description}
              delay={index * 0.04}
            />
          ))}
        </div>
      </div>
    </section>
  );
};
