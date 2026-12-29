import React from "react";
import { motion } from "framer-motion";

export const PageHeader = ({ title, description, action, icon: Icon, eyebrow }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: -8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.22, ease: [0.22, 1, 0.36, 1] }}
      className="mb-6 pb-5 border-b border-border"
    >
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="space-y-1 min-w-0">
          {eyebrow && (
            <p className="section-eyebrow mb-1">{eyebrow}</p>
          )}
          <div className="flex items-center gap-2.5">
            {Icon && (
              <div className="h-9 w-9 rounded-md bg-primary/10 border border-primary/20 flex items-center justify-center flex-shrink-0">
                <Icon className="h-4 w-4 text-primary" />
              </div>
            )}
            <h1 className="font-heading text-2xl sm:text-3xl font-semibold tracking-tight text-foreground truncate">
              {title}
            </h1>
          </div>
          {description && (
            <p className="text-sm text-muted-foreground max-w-2xl">
              {description}
            </p>
          )}
        </div>
        {action && <div className="flex-shrink-0 flex items-center gap-2">{action}</div>}
      </div>
    </motion.div>
  );
};
