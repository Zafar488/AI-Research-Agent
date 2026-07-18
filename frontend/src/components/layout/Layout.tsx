import type { ReactNode } from "react";
import { motion } from "framer-motion";
import { Sidebar } from "./Sidebar";
import { Navbar } from "./Navbar";
import { Footer } from "./Footer";

export function Layout({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-screen bg-panel-light dark:bg-surface-dark bg-grid-pattern bg-[length:32px_32px]">
      <Sidebar />
      <div className="flex flex-1 flex-col min-w-0">
        <Navbar />
        <motion.main
          key={typeof window !== "undefined" ? window.location.pathname : "main"}
          initial={{ opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
          className="flex-1 px-4 py-6 lg:px-8 lg:py-8"
        >
          {children}
        </motion.main>
        <Footer />
      </div>
    </div>
  );
}
