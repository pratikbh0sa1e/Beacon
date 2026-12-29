import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Home, ArrowLeft, Search, MessageSquare } from "lucide-react";
import { Button } from "../components/ui/button";

export const NotFoundPage = () => {
  const navigate = useNavigate();

  const suggestions = [
    { icon: Home, label: "Dashboard", path: "/" },
    { icon: Search, label: "Documents", path: "/documents" },
    { icon: MessageSquare, label: "AI Assistant", path: "/ai-chat" },
  ];

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-background relative overflow-hidden">
      <div className="pointer-events-none absolute inset-0 hairline-grid opacity-45 [mask-image:radial-gradient(ellipse_60%_50%_at_50%_50%,black_20%,transparent_100%)]" />

      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.25, ease: [0.22, 1, 0.36, 1] }}
        className="relative z-10 w-full max-w-lg surface-panel p-8 sm:p-10 text-center space-y-6 shadow-elevated"
      >
        <div className="space-y-2">
          <p className="font-mono text-xs uppercase tracking-widest text-primary">
            Error 404
          </p>
          <h1 className="font-heading text-3xl sm:text-4xl font-semibold tracking-tight text-foreground">
            Page not found
          </h1>
          <p className="text-sm text-muted-foreground max-w-sm mx-auto">
            The route you requested doesn&apos;t exist or may have been moved.
          </p>
        </div>

        <div className="grid grid-cols-3 gap-2.5 pt-2">
          {suggestions.map((item) => {
            const Icon = item.icon;
            return (
              <button
                key={item.path}
                type="button"
                onClick={() => navigate(item.path)}
                className="surface-interactive py-4 px-2 flex flex-col items-center gap-2 text-xs font-medium text-foreground"
              >
                <Icon className="h-4 w-4 text-primary" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </div>

        <div className="flex flex-col sm:flex-row gap-2.5 justify-center pt-2">
          <Button onClick={() => navigate(-1)} variant="outline" className="gap-1.5">
            <ArrowLeft className="h-4 w-4" />
            Go back
          </Button>
          <Button onClick={() => navigate("/")} className="gap-1.5">
            <Home className="h-4 w-4" />
            Return home
          </Button>
        </div>
      </motion.div>
    </div>
  );
};
