import React from "react";
import { motion } from "framer-motion";
import { cn } from "../../lib/utils";

export const FeatureCard = ({
  icon: Icon,
  title,
  description,
  index = 0,
  delay = 0,
  featured = false,
}) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 14 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-60px" }}
      transition={{ duration: 0.3, delay, ease: [0.22, 1, 0.36, 1] }}
      className={cn(
        "surface-interactive p-6 flex flex-col justify-between gap-5",
        featured && "md:col-span-2 bg-gradient-to-br from-card to-secondary/40"
      )}
    >
      <div className="flex items-start justify-between gap-4">
        <div className="h-10 w-10 rounded-md bg-primary/10 border border-primary/20 flex items-center justify-center flex-shrink-0">
          <Icon className="h-[18px] w-[18px] text-primary" />
        </div>
        <span className="font-mono text-[11px] text-muted-foreground tabular-nums">
          {String(index + 1).padStart(2, "0")}
        </span>
      </div>

      <div className="space-y-1.5">
        <h3 className="font-heading text-lg font-semibold tracking-tight text-foreground">
          {title}
        </h3>
        <p className="text-sm text-muted-foreground leading-relaxed">
          {description}
        </p>
      </div>
    </motion.div>
  );
};
