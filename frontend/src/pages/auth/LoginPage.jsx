import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { Mail, Lock, LogIn, Moon, Sun, ShieldCheck, FileText, Sparkles, Loader2 } from "lucide-react";
import { useAuthStore } from "../../stores/authStore";
import { useThemeStore } from "../../stores/themeStore";
import { authAPI } from "../../services/api";
import { Button } from "../../components/ui/button";
import { Input } from "../../components/ui/input";
import { Label } from "../../components/ui/label";
import { toast } from "sonner";

export const LoginPage = () => {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const { setAuth } = useAuthStore();
  const { theme, toggleTheme } = useThemeStore();
  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await authAPI.login({ email, password });
      const { access_token, user } = response.data;

      setAuth(access_token, user);
      toast.success("Login successful!");

      if (!user.approved) {
        navigate("/pending-approval");
      } else {
        navigate("/");
      }
    } catch (error) {
      console.error("Login error:", error);

      if (error.code === "ERR_NETWORK") {
        toast.error("Cannot connect to server. Is the backend running?");
      } else if (error.response && error.response.status === 403) {
        const errorDetail = error.response.data?.detail || "";

        if (errorDetail.includes("verify your email")) {
          toast.error("Please verify your email address before logging in");
          navigate("/resend-verification");
          return;
        }

        navigate("/pending-approval");
        return;
      } else {
        toast.error(
          error.response?.data?.detail ||
            "Login failed. Please check your credentials."
        );
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen grid lg:grid-cols-12 bg-background">
      {/* Left: Editorial Brand Panel (desktop) */}
      <aside className="hidden lg:flex lg:col-span-5 relative flex-col justify-between p-12 border-r border-border bg-secondary/40 overflow-hidden">
        <div className="pointer-events-none absolute inset-0 hairline-grid opacity-55 [mask-image:radial-gradient(ellipse_90%_80%_at_20%_20%,black_30%,transparent_100%)]" />

        <Link to="/" className="relative z-10 flex items-center gap-2.5 w-fit">
          <div className="h-9 w-9 rounded-md bg-primary flex items-center justify-center shadow-subtle">
            <span className="font-heading text-base font-bold text-primary-foreground">
              B
            </span>
          </div>
          <span className="font-heading text-xl font-semibold tracking-tight text-foreground">
            BEACON
          </span>
        </Link>

        <div className="relative z-10 space-y-6 max-w-md">
          <p className="section-eyebrow">Policy Intelligence</p>
          <h2 className="font-heading text-3xl font-semibold tracking-tight text-foreground leading-tight">
            Authoritative access to government education policies.
          </h2>
          <p className="text-sm text-muted-foreground leading-relaxed">
            Search circulars, compare amendments, review OCR-extracted PDFs, and
            query an AI assistant grounded in verified institutional documents.
          </p>

          <div className="space-y-3 pt-2">
            {[
              { icon: Sparkles, text: "Hybrid semantic & full-text search with citations" },
              { icon: ShieldCheck, text: "Role- and institution-scoped access control" },
              { icon: FileText, text: "Version lineage across document families" },
            ].map(({ icon: Icon, text }) => (
              <div key={text} className="flex items-center gap-3 text-sm text-foreground/85">
                <div className="h-7 w-7 rounded-md bg-primary/10 border border-primary/20 flex items-center justify-center flex-shrink-0">
                  <Icon className="h-3.5 w-3.5 text-primary" />
                </div>
                <span>{text}</span>
              </div>
            ))}
          </div>
        </div>

        <p className="relative z-10 font-mono text-[11px] text-muted-foreground">
          BEACON v2.0 &middot; Document Intelligence System
        </p>
      </aside>

      {/* Right: Auth Form */}
      <main className="lg:col-span-7 flex flex-col justify-center items-center px-4 sm:px-8 py-12 relative">
        <div className="absolute top-4 right-4">
          <Button
            variant="ghost"
            size="icon"
            onClick={toggleTheme}
            aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
            className="h-9 w-9 text-muted-foreground hover:text-foreground"
          >
            {theme === "dark" ? (
              <Sun className="h-[18px] w-[18px]" />
            ) : (
              <Moon className="h-[18px] w-[18px]" />
            )}
          </Button>
        </div>

        <motion.div
          initial={{ opacity: 0, y: 12 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.25, ease: [0.22, 1, 0.36, 1] }}
          className="w-full max-w-sm space-y-6"
        >
          {/* Mobile Brand */}
          <div className="lg:hidden flex items-center gap-2.5 mb-2">
            <div className="h-8 w-8 rounded-md bg-primary flex items-center justify-center">
              <span className="font-heading text-sm font-bold text-primary-foreground">
                B
              </span>
            </div>
            <span className="font-heading text-lg font-semibold text-foreground">
              BEACON
            </span>
          </div>

          <div className="space-y-1.5">
            <h1 className="font-heading text-2xl font-semibold tracking-tight text-foreground">
              Sign in to your workspace
            </h1>
            <p className="text-sm text-muted-foreground">
              Enter your registered email and password to continue.
            </p>
          </div>

          <form onSubmit={handleLogin} className="space-y-4">
            <div className="space-y-1.5">
              <Label htmlFor="email" className="text-xs font-medium">
                Email address
              </Label>
              <div className="relative">
                <Mail className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <Input
                  id="email"
                  type="email"
                  placeholder="name@institution.edu"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="pl-9 h-10 bg-card"
                  autoComplete="email"
                  required
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <Label htmlFor="password" className="text-xs font-medium">
                Password
              </Label>
              <div className="relative">
                <Lock className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
                <Input
                  id="password"
                  type="password"
                  placeholder="Enter your password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="pl-9 h-10 bg-card"
                  autoComplete="current-password"
                  required
                />
              </div>
            </div>

            <Button type="submit" className="w-full h-10 gap-2" disabled={loading}>
              {loading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Signing in...
                </>
              ) : (
                <>
                  <LogIn className="h-4 w-4" />
                  Sign in
                </>
              )}
            </Button>
          </form>

          <p className="text-center text-sm text-muted-foreground">
            Don&apos;t have an account?{" "}
            <Link
              to="/register"
              className="font-medium text-primary hover:underline underline-offset-4"
            >
              Create account
            </Link>
          </p>
        </motion.div>
      </main>
    </div>
  );
};
