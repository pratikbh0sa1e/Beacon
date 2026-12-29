import React from "react";
import { motion } from "framer-motion";

export const AudienceCard = ({ icon: Icon, title, description, delay = 0 }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, margin: "-60px" }}
      transition={{ duration: 0.25, delay, ease: [0.22, 1, 0.36, 1] }}
      className="surface-interactive p-6 flex flex-col gap-4 h-full"
    >
      <div className="h-10 w-10 rounded-md bg-primary/10 border border-primary/20 flex items-center justify-center flex-shrink-0">
        <Icon className="h-[18px] w-[18px] text-primary" />
      </div>
      <div className="space-y-1.5">
        <h3 className="font-heading text-base font-semibold tracking-tight text-foreground">
          {title}
        </h3>
        <p className="text-sm text-muted-foreground leading-relaxed">
          {description}
        </p>
      </div>
    </motion.div>
  );
};
