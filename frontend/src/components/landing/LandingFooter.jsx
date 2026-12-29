import React from "react";
import { Link } from "react-router-dom";

export const LandingFooter = () => {
  return (
    <footer className="bg-card py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8 pb-8 border-b border-border">
          <div className="space-y-3">
            <div className="flex items-center gap-2.5">
              <div className="h-8 w-8 rounded-md bg-primary flex items-center justify-center">
                <span className="font-heading text-sm font-bold text-primary-foreground">
                  B
                </span>
              </div>
              <span className="font-heading text-lg font-semibold tracking-tight text-foreground">
                BEACON
              </span>
            </div>
            <p className="text-sm text-muted-foreground max-w-xs leading-relaxed">
              Government Policy Intelligence Platform for Indian education
              bodies and institutions.
            </p>
            <span className="inline-flex items-center rounded border border-border bg-secondary px-2 py-0.5 font-mono text-[11px] text-muted-foreground">
              v2.0.0
            </span>
          </div>

          <div>
            <h3 className="font-mono text-[11px] uppercase tracking-wider text-muted-foreground mb-3">
              Platform
            </h3>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li>
                <a href="#features" className="hover:text-foreground transition-colors">
                  Capabilities
                </a>
              </li>
              <li>
                <a href="#workflow" className="hover:text-foreground transition-colors">
                  Workflow
                </a>
              </li>
              <li>
                <a
                  href={`${import.meta.env.VITE_API_URL || "http://localhost:8000"}/docs`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="hover:text-foreground transition-colors"
                >
                  API Documentation
                </a>
              </li>
            </ul>
          </div>

          <div>
            <h3 className="font-mono text-[11px] uppercase tracking-wider text-muted-foreground mb-3">
              Access
            </h3>
            <ul className="space-y-2 text-sm text-muted-foreground">
              <li>
                <Link to="/login" className="hover:text-foreground transition-colors">
                  Sign in
                </Link>
              </li>
              <li>
                <Link to="/register" className="hover:text-foreground transition-colors">
                  Create account
                </Link>
              </li>
            </ul>
          </div>
        </div>

        <div className="pt-6 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-muted-foreground">
          <p>&copy; {new Date().getFullYear()} BEACON Policy Intelligence Platform.</p>
          <p className="font-mono text-[11px]">Built for grounded public policy access.</p>
        </div>
      </div>
    </footer>
  );
};
