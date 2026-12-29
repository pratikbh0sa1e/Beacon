import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { ArrowRight } from "lucide-react";
import { Button } from "../ui/button";
import { ThemeToggle } from "../layout/ThemeToggle";
import { useAuthStore } from "../../stores/authStore";

export const LandingHeader = ({ transparent = false }) => {
  const navigate = useNavigate();
  const { isAuthenticated, user } = useAuthStore();

  return (
    <header
      className={`fixed top-0 left-0 right-0 z-50 h-14 transition-colors duration-200 ${
        transparent
          ? "bg-transparent"
          : "bg-background/85 backdrop-blur-md border-b border-border"
      }`}
    >
      <div className="max-w-7xl mx-auto h-full px-4 sm:px-6 lg:px-8 flex items-center justify-between gap-4">
        <Link to="/" className="flex items-center gap-2.5 group">
          <div className="h-8 w-8 rounded-md bg-primary flex items-center justify-center shadow-subtle transition-transform duration-150 group-hover:scale-[1.04]">
            <span className="font-heading text-sm font-bold text-primary-foreground">
              B
            </span>
          </div>
          <span className="font-heading text-lg font-semibold tracking-tight text-foreground">
            BEACON
          </span>
        </Link>

        <nav
          aria-label="Landing navigation"
          className="hidden md:flex items-center gap-6 text-sm text-muted-foreground"
        >
          <a href="#features" className="hover:text-foreground transition-colors">
            Capabilities
          </a>
          <a href="#workflow" className="hover:text-foreground transition-colors">
            Workflow
          </a>
          <a href="#ecosystem" className="hover:text-foreground transition-colors">
            Ecosystem
          </a>
        </nav>

        <div className="flex items-center gap-2">
          <ThemeToggle />
          {isAuthenticated && user?.approved ? (
            <Button size="sm" onClick={() => navigate("/")} className="gap-1.5">
              Open Workspace
              <ArrowRight className="h-3.5 w-3.5" />
            </Button>
          ) : (
            <>
              <Link to="/login">
                <Button variant="ghost" size="sm" className="hidden sm:inline-flex">
                  Sign in
                </Button>
              </Link>
              <Link to="/register">
                <Button size="sm" className="gap-1.5">
                  Get started
                  <ArrowRight className="h-3.5 w-3.5" />
                </Button>
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
};
