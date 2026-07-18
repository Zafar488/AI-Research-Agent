import type { HTMLAttributes, ReactNode } from "react";
import { motion } from "framer-motion";

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode;
  hover?: boolean;
}

export function Card({ children, className = "", hover = false, ...props }: CardProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
      whileHover={hover ? { y: -4, transition: { duration: 0.2 } } : undefined}
      className={`rounded-2xl border border-border-light dark:border-border-dark bg-surface-light dark:bg-panel-dark shadow-soft ${hover ? "hover:shadow-panel hover:border-brand-300 dark:hover:border-brand-600" : ""} transition-all duration-200 ${className}`}
      {...(props as any)}
    >
      {children}
    </motion.div>
  );
}
