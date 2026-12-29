import React, { useState } from "react";
import { motion } from "framer-motion";
import { Play, Video } from "lucide-react";

export const DemoVideoSection = ({ videoUrl, thumbnailUrl }) => {
  const [isPlaying, setIsPlaying] = useState(false);

  return (
    <section className="py-20 lg:py-24 px-4 sm:px-6 lg:px-8 border-b border-border">
      <div className="max-w-5xl mx-auto">
        <div className="text-center max-w-2xl mx-auto mb-10 space-y-3">
          <p className="section-eyebrow justify-center">Walkthrough</p>
          <h2 className="font-heading text-3xl sm:text-4xl font-semibold tracking-tight text-foreground">
            See BEACON in action
          </h2>
          <p className="text-base text-muted-foreground">
            Explore document ingestion, approval workflows, and citation-backed AI answers.
          </p>
        </div>

        <motion.div
          initial={{ opacity: 0, y: 14 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.35 }}
          className="surface-panel overflow-hidden shadow-elevated"
        >
          <div className="relative w-full" style={{ paddingBottom: "56.25%" }}>
            {videoUrl && isPlaying ? (
              <iframe
                className="absolute inset-0 w-full h-full"
                src={videoUrl}
                title="BEACON Demo Video"
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                allowFullScreen
              />
            ) : (
              <div className="absolute inset-0 bg-secondary/40 hairline-grid flex items-center justify-center">
                {thumbnailUrl ? (
                  <div className="relative w-full h-full">
                    <img
                      src={thumbnailUrl}
                      alt="BEACON walkthrough thumbnail"
                      className="w-full h-full object-cover"
                    />
                    <button
                      type="button"
                      onClick={() => setIsPlaying(true)}
                      aria-label="Play demo video"
                      className="absolute inset-0 flex items-center justify-center bg-black/35 hover:bg-black/45 transition-colors group"
                    >
                      <div className="h-16 w-16 rounded-full bg-primary flex items-center justify-center shadow-floating transition-transform duration-150 group-hover:scale-105">
                        <Play className="h-7 w-7 text-primary-foreground ml-0.5" />
                      </div>
                    </button>
                  </div>
                ) : (
                  <div className="text-center p-8 bg-card/90 backdrop-blur-sm border border-border rounded-lg shadow-subtle max-w-md mx-4">
                    <div className="inline-flex h-12 w-12 items-center justify-center rounded-md bg-primary/10 border border-primary/20 mb-4">
                      <Video className="h-5 w-5 text-primary" />
                    </div>
                    <h3 className="font-heading text-lg font-semibold text-foreground mb-1.5">
                      Product walkthrough coming soon
                    </h3>
                    <p className="text-sm text-muted-foreground">
                      A recorded demonstration of BEACON&apos;s ingestion and RAG pipeline will be published here.
                    </p>
                  </div>
                )}
              </div>
            )}
          </div>
        </motion.div>
      </div>
    </section>
  );
};
