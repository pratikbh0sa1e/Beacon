import React from "react";
import { Link, useLocation } from "react-router-dom";
import { motion, AnimatePresence } from "framer-motion";
import {
  Home,
  FileText,
  Upload,
  MessageSquare,
  Users,
  Building2,
  BarChart3,
  Shield,
  Activity,
  X,
  Star,
  CheckCircle,
  StickyNote,
  Database,
  HelpCircle,
  Globe,
  FileSearch,
} from "lucide-react";
import { useAuthStore } from "../../stores/authStore";
import { ADMIN_ROLES, DOCUMENT_MANAGER_ROLES } from "../../constants/roles";
import { Button } from "../ui/button";
import { cn } from "../../lib/utils";

const getDataSourceMenuItems = (userRole) => {
  if (!userRole || userRole === "student" || userRole === "public_viewer") {
    return [];
  }
  if (userRole === "ministry_admin" || userRole === "university_admin") {
    return [
      { icon: Database, label: "Submit Request", path: "/admin/data-sources" },
      { icon: Database, label: "My Requests", path: "/admin/my-data-source-requests" },
    ];
  }
  if (userRole === "developer") {
    return [
      { icon: Shield, label: "Pending Approvals", path: "/admin/data-source-approvals" },
      { icon: Database, label: "Active Sources", path: "/admin/active-sources" },
      { icon: Database, label: "All Requests", path: "/admin/my-data-source-requests" },
    ];
  }
  return [];
};

export const Sidebar = ({ isOpen, onClose }) => {
  const location = useLocation();
  const { user } = useAuthStore();
  const role = user?.role;

  const groups = [
    {
      title: "Workspace",
      items: [
        { icon: Home, label: "Dashboard", path: "/", show: true },
        { icon: FileText, label: "Documents", path: "/documents", show: true },
        { icon: MessageSquare, label: "AI Assistant", path: "/ai-chat", show: true },
        { icon: Star, label: "Bookmarks", path: "/bookmarks", show: true },
        { icon: StickyNote, label: "My Notes", path: "/notes", show: true },
        {
          icon: Upload,
          label: "Upload",
          path: "/upload",
          show: DOCUMENT_MANAGER_ROLES.includes(role),
        },
      ].filter((i) => i.show),
    },
    {
      title: "Governance",
      items: [
        {
          icon: CheckCircle,
          label: "Approvals",
          path: "/approvals",
          show: ["developer", "ministry_admin", "university_admin"].includes(role),
        },
        {
          icon: FileSearch,
          label: "OCR Review",
          path: "/ocr-review",
          show: ["developer", "ministry_admin", "university_admin", "document_officer"].includes(role),
        },
      ].filter((i) => i.show),
    },
    {
      title: "Administration",
      items: [
        { icon: Users, label: "Users", path: "/admin/users", show: ADMIN_ROLES.includes(role) },
        { icon: Building2, label: "Institutions", path: "/admin/institutions", show: ADMIN_ROLES.includes(role) },
        { icon: BarChart3, label: "Analytics", path: "/admin/analytics", show: ADMIN_ROLES.includes(role) },
        { icon: Globe, label: "Web Scraping", path: "/admin/web-scraping", show: ADMIN_ROLES.includes(role) },
        { icon: Activity, label: "System Health", path: "/admin/system", show: role === "developer" },
      ].filter((i) => i.show),
    },
    {
      title: "Data Sources",
      items: getDataSourceMenuItems(role),
    },
  ].filter((g) => g.items.length > 0);

  return (
    <>
      <AnimatePresence>
        {isOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.15 }}
            className="fixed inset-0 z-40 bg-background/70 backdrop-blur-sm lg:hidden"
            onClick={onClose}
          />
        )}
      </AnimatePresence>

      <aside
        aria-label="Primary navigation"
        className={cn(
          "fixed top-14 left-0 z-40 h-[calc(100vh-3.5rem)] w-64 border-r border-border bg-card transition-transform duration-200 ease-out",
          isOpen ? "translate-x-0" : "-translate-x-full"
        )}
      >
        <div className="flex h-full flex-col">
          <div className="flex items-center justify-between px-4 h-12 border-b border-border lg:hidden">
            <span className="font-heading text-sm font-semibold">Navigation</span>
            <Button variant="ghost" size="icon" onClick={onClose} aria-label="Close navigation">
              <X className="h-4 w-4" />
            </Button>
          </div>

          <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-5 scrollbar-hide">
            {groups.map((group) => (
              <div key={group.title} className="space-y-1">
                <p className="px-2.5 pb-1 font-mono text-[10px] font-medium uppercase tracking-wider text-muted-foreground">
                  {group.title}
                </p>
                {group.items.map((item) => {
                  const Icon = item.icon;
                  const isActive =
                    item.path === "/"
                      ? location.pathname === "/"
                      : location.pathname.startsWith(item.path);

                  return (
                    <Link
                      key={item.path}
                      to={item.path}
                      onClick={() => {
                        if (window.innerWidth < 1024) onClose();
                      }}
                      className={cn(
                        "relative flex items-center gap-2.5 rounded-md px-2.5 py-2 text-sm font-medium transition-colors duration-150",
                        isActive
                          ? "text-primary"
                          : "text-muted-foreground hover:text-foreground hover:bg-surface-hover"
                      )}
                    >
                      {isActive && (
                        <motion.span
                          layoutId="sidebar-active-pill"
                          transition={{ type: "spring", stiffness: 420, damping: 32 }}
                          className="absolute inset-0 rounded-md bg-primary/10 border border-primary/20"
                        />
                      )}
                      <Icon className="relative z-10 h-4 w-4 flex-shrink-0" />
                      <span className="relative z-10 truncate">{item.label}</span>
                    </Link>
                  );
                })}
              </div>
            ))}
          </nav>

          <div className="border-t border-border p-3">
            <Link
              to="/support"
              onClick={() => {
                if (window.innerWidth < 1024) onClose();
              }}
              className="flex items-center gap-2.5 rounded-md px-2.5 py-2 text-sm text-muted-foreground hover:text-foreground hover:bg-surface-hover transition-colors"
            >
              <HelpCircle className="h-4 w-4 flex-shrink-0" />
              <span>Help &amp; Support</span>
            </Link>
          </div>
        </div>
      </aside>
    </>
  );
};
