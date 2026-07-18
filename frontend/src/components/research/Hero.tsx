import { motion } from "framer-motion";
import { FiZap } from "react-icons/fi";

export function Hero() {
  return (
    <div className="relative overflow-hidden rounded-3xl border border-border-light dark:border-border-dark bg-surface-light dark:bg-panel-dark px-6 py-14 sm:py-16 text-center bg-hero-gradient">
      <motion.div
        className="absolute -top-10 right-10 h-40 w-40 rounded-full bg-brand-500/20 blur-3xl animate-float"
        aria-hidden
      />
      <motion.div
        className="absolute -bottom-10 left-10 h-32 w-32 rounded-full bg-purple-500/10 blur-3xl animate-float"
        style={{ animationDelay: "1.5s" }}
        aria-hidden
      />

      <motion.div
        initial={{ opacity: 0, scale: 0.9 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.4 }}
        className="relative mx-auto mb-5 grid h-14 w-14 place-items-center rounded-2xl bg-gradient-to-br from-brand-500 to-brand-700 text-white shadow-glow"
      >
        <FiZap className="h-7 w-7" />
      </motion.div>

      <motion.h1
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4, delay: 0.1 }}
        className="relative font-display text-3xl sm:text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white"
      >
        AI Research Assistant
      </motion.h1>
      <motion.p
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4, delay: 0.2 }}
        className="relative mx-auto mt-3 max-w-xl text-sm sm:text-base text-slate-500 dark:text-slate-400"
      >
        Search the live web, synthesize real sources with an LLM, and get a
        structured, cited research report in seconds.
      </motion.p>
    </div>
  );
}
