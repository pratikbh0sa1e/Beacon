import React, { useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  FileText,
  Users,
  Upload,
  Clock,
  ArrowUpRight,
  MessageSquare,
  Star,
  ChevronRight,
} from "lucide-react";
import { useNavigate } from "react-router-dom";
import { useAuthStore } from "../stores/authStore";
import { documentAPI, userAPI } from "../services/api";
import { PageHeader } from "../components/common/PageHeader";
import { Button } from "../components/ui/button";
import { Badge } from "../components/ui/badge";
import { formatRelativeTime } from "../utils/dateFormat";
import { ADMIN_ROLES, DOCUMENT_MANAGER_ROLES } from "../constants/roles";

// Static class maps so Tailwind never purges accent styles in production builds
const TONE_STYLES = {
  primary: {
    wrap: "bg-primary/10 border-primary/20",
    icon: "text-primary",
  },
  info: {
    wrap: "bg-info/10 border-info/20",
    icon: "text-info",
  },
  warning: {
    wrap: "bg-warning/10 border-warning/20",
    icon: "text-warning",
  },
  success: {
    wrap: "bg-success/10 border-success/20",
    icon: "text-success",
  },
};

const StatCard = ({ title, value, subtitle, icon: Icon, tone = "primary", onClick, loading }) => {
  const styles = TONE_STYLES[tone] || TONE_STYLES.primary;

  return (
    <motion.button
      type="button"
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={{ y: -2 }}
      transition={{ duration: 0.2, ease: [0.22, 1, 0.36, 1] }}
      onClick={onClick}
      className="surface-interactive p-5 text-left w-full group flex flex-col justify-between gap-4"
    >
      <div className="flex items-start justify-between w-full">
        <div className={`h-9 w-9 rounded-md border flex items-center justify-center ${styles.wrap}`}>
          <Icon className={`h-4 w-4 ${styles.icon}`} />
        </div>
        <ArrowUpRight className="h-4 w-4 text-muted-foreground/60 transition-transform duration-150 group-hover:translate-x-0.5 group-hover:-translate-y-0.5 group-hover:text-foreground" />
      </div>
      <div>
        <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider font-mono">
          {title}
        </p>
        {loading ? (
          <div className="h-8 w-16 mt-2 skeleton-shimmer" />
        ) : (
          <p className="font-heading text-3xl font-semibold mt-1 text-foreground tabular-nums">
            {value}
          </p>
        )}
        {subtitle && (
          <p className="text-xs text-muted-foreground mt-1">{subtitle}</p>
        )}
      </div>
    </motion.button>
  );
};

export const DashboardPage = () => {
  const { user } = useAuthStore();
  const navigate = useNavigate();
  const [stats, setStats] = useState({ documents: 0, users: 0, pending: 0 });
  const [recentDocs, setRecentDocs] = useState([]);
  const [loading, setLoading] = useState(true);

  const isAdmin = ADMIN_ROLES.includes(user?.role);
  const canUpload = DOCUMENT_MANAGER_ROLES.includes(user?.role);

  useEffect(() => {
    let active = true;

    const fetchDashboardData = async () => {
      try {
        const docsResponse = await documentAPI.listDocuments({ limit: 6 });
        if (!active) return;
        setRecentDocs(docsResponse.data?.documents || []);
        setStats((prev) => ({
          ...prev,
          documents: docsResponse.data?.total || 0,
        }));

        if (ADMIN_ROLES.includes(user?.role)) {
          const usersResponse = await userAPI.listUsers();
          if (!active) return;
          setStats((prev) => ({
            ...prev,
            users: usersResponse.data?.length || 0,
            pending: usersResponse.data?.filter((u) => !u.approved).length || 0,
          }));
        }
      } catch (error) {
        console.error("Error fetching dashboard data:", error);
      } finally {
        if (active) setLoading(false);
      }
    };

    fetchDashboardData();
    return () => {
      active = false;
    };
  }, [user?.role]);

  return (
    <div className="space-y-6">
      <PageHeader
        eyebrow="Overview"
        title={`Welcome back, ${user?.name || "User"}`}
        description="Monitor repository activity, jump into recent policy documents, or query the AI assistant."
        action={
          <div className="flex items-center gap-2">
            {canUpload && (
              <Button size="sm" onClick={() => navigate("/upload")} className="gap-1.5">
                <Upload className="h-3.5 w-3.5" />
                Upload
              </Button>
            )}
            <Button
              size="sm"
              variant="outline"
              onClick={() => navigate("/ai-chat")}
              className="gap-1.5 bg-card"
            >
              <MessageSquare className="h-3.5 w-3.5" />
              Ask AI
            </Button>
          </div>
        }
      />

      {/* Metrics Grid — only real API-backed counts */}
      <div
        className={`grid gap-4 sm:grid-cols-2 ${
          isAdmin ? "lg:grid-cols-3" : "lg:grid-cols-2"
        }`}
      >
        <StatCard
          title="Documents"
          value={stats.documents}
          subtitle="Accessible in your workspace"
          icon={FileText}
          tone="primary"
          loading={loading}
          onClick={() => navigate("/documents")}
        />
        {isAdmin && (
          <>
            <StatCard
              title="Registered Users"
              value={stats.users}
              subtitle="Across managed institutions"
              icon={Users}
              tone="info"
              loading={loading}
              onClick={() => navigate("/admin/users")}
            />
            <StatCard
              title="Pending Approvals"
              value={stats.pending}
              subtitle="Users awaiting verification"
              icon={Clock}
              tone="warning"
              loading={loading}
              onClick={() => navigate("/admin/users")}
            />
          </>
        )}
        {!isAdmin && (
          <StatCard
            title="AI Policy Assistant"
            value="Ready"
            subtitle="Hybrid search with citations"
            icon={MessageSquare}
            tone="success"
            loading={false}
            onClick={() => navigate("/ai-chat")}
          />
        )}
      </div>

      {/* Main Content Split */}
      <div className="grid gap-5 lg:grid-cols-3">
        {/* Recent Documents */}
        <section className="surface-panel lg:col-span-2 overflow-hidden">
          <div className="px-5 py-4 border-b border-border flex items-center justify-between">
            <div>
              <h2 className="font-heading text-base font-semibold text-foreground">
                Recent Documents
              </h2>
              <p className="text-xs text-muted-foreground mt-0.5">
                Latest policy records available to your role
              </p>
            </div>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => navigate("/documents")}
              className="text-xs gap-1"
            >
              View all
              <ChevronRight className="h-3.5 w-3.5" />
            </Button>
          </div>

          {loading ? (
            <div className="p-5 space-y-3">
              {[0, 1, 2, 3].map((idx) => (
                <div key={idx} className="flex items-center justify-between gap-4">
                  <div className="flex items-center gap-3 flex-1">
                    <div className="h-9 w-9 skeleton-shimmer flex-shrink-0" />
                    <div className="space-y-1.5 flex-1">
                      <div className="h-4 w-2/3 skeleton-shimmer" />
                      <div className="h-3 w-1/4 skeleton-shimmer" />
                    </div>
                  </div>
                  <div className="h-5 w-16 skeleton-shimmer rounded-full" />
                </div>
              ))}
            </div>
          ) : recentDocs.length === 0 ? (
            <div className="px-6 py-14 text-center">
              <div className="h-11 w-11 rounded-lg bg-secondary border border-border flex items-center justify-center mx-auto mb-3">
                <FileText className="h-5 w-5 text-muted-foreground" />
              </div>
              <p className="text-sm font-medium text-foreground">No documents yet</p>
              <p className="text-xs text-muted-foreground mt-1 mb-4">
                {canUpload
                  ? "Upload your first policy document to begin indexing."
                  : "Documents approved for your role will appear here."}
              </p>
              {canUpload && (
                <Button size="sm" onClick={() => navigate("/upload")}>
                  <Upload className="h-3.5 w-3.5 mr-1.5" />
                  Upload Document
                </Button>
              )}
            </div>
          ) : (
            <ul className="divide-y divide-border">
              {recentDocs.slice(0, 6).map((doc) => (
                <li key={doc.id}>
                  <button
                    type="button"
                    onClick={() => navigate(`/documents/${doc.id}`)}
                    className="w-full px-5 py-3.5 flex items-center justify-between gap-4 hover:bg-surface-hover transition-colors text-left group"
                  >
                    <div className="flex items-center gap-3 min-w-0 flex-1">
                      <div className="h-8 w-8 rounded-md bg-secondary border border-border flex items-center justify-center flex-shrink-0">
                        <FileText className="h-4 w-4 text-primary" />
                      </div>
                      <div className="min-w-0 flex-1">
                        <p className="text-sm font-medium text-foreground truncate group-hover:text-primary transition-colors">
                          {doc.title}
                        </p>
                        <p className="font-mono text-[11px] text-muted-foreground mt-0.5">
                          {formatRelativeTime(doc.created_at)}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center gap-2 flex-shrink-0">
                      {doc.category && (
                        <Badge variant="outline" className="text-[11px] font-normal capitalize">
                          {doc.category}
                        </Badge>
                      )}
                      <ChevronRight className="h-4 w-4 text-muted-foreground/50 group-hover:text-foreground transition-colors" />
                    </div>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>

        {/* Quick Actions */}
        <section className="surface-panel p-5 flex flex-col gap-4 h-fit">
          <div>
            <h2 className="font-heading text-base font-semibold text-foreground">
              Quick Actions
            </h2>
            <p className="text-xs text-muted-foreground mt-0.5">
              Common workflows for your account
            </p>
          </div>
          <div className="space-y-2">
            {canUpload && (
              <Button
                className="w-full justify-between"
                onClick={() => navigate("/upload")}
              >
                <span className="flex items-center gap-2">
                  <Upload className="h-4 w-4" />
                  Upload Document
                </span>
                <ChevronRight className="h-4 w-4 opacity-70" />
              </Button>
            )}
            <Button
              variant="outline"
              className="w-full justify-between bg-background"
              onClick={() => navigate("/documents")}
            >
              <span className="flex items-center gap-2">
                <FileText className="h-4 w-4 text-muted-foreground" />
                Browse Documents
              </span>
              <ChevronRight className="h-4 w-4 text-muted-foreground" />
            </Button>
            <Button
              variant="outline"
              className="w-full justify-between bg-background"
              onClick={() => navigate("/ai-chat")}
            >
              <span className="flex items-center gap-2">
                <MessageSquare className="h-4 w-4 text-muted-foreground" />
                Ask AI Assistant
              </span>
              <ChevronRight className="h-4 w-4 text-muted-foreground" />
            </Button>
            <Button
              variant="outline"
              className="w-full justify-between bg-background"
              onClick={() => navigate("/bookmarks")}
            >
              <span className="flex items-center gap-2">
                <Star className="h-4 w-4 text-muted-foreground" />
                Saved Bookmarks
              </span>
              <ChevronRight className="h-4 w-4 text-muted-foreground" />
            </Button>
          </div>
        </section>
      </div>
    </div>
  );
};
