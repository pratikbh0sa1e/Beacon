import React, { useEffect } from "react";
import { useNavigate } from "react-router-dom";
import {
  Home,
  FileText,
  Star,
  StickyNote,
  MessageSquare,
  Upload,
  CheckCircle,
  FileSearch,
  Users,
  Building2,
  BarChart3,
  Globe,
  Activity,
  HelpCircle,
  User,
  Settings,
  Sun,
  Moon,
} from "lucide-react";
import {
  CommandDialog,
  CommandEmpty,
  CommandGroup,
  CommandInput,
  CommandItem,
  CommandList,
  CommandSeparator,
} from "../ui/command";
import { useAuthStore } from "../../stores/authStore";
import { useThemeStore } from "../../stores/themeStore";
import { ADMIN_ROLES, DOCUMENT_MANAGER_ROLES } from "../../constants/roles";

export const CommandPalette = ({ open, onOpenChange }) => {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const { theme, toggleTheme } = useThemeStore();

  useEffect(() => {
    const down = (e) => {
      if ((e.key === "k" || e.key === "K") && (e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        onOpenChange(!open);
      }
    };
    document.addEventListener("keydown", down);
    return () => document.removeEventListener("keydown", down);
  }, [open, onOpenChange]);

  const go = (path) => {
    onOpenChange(false);
    navigate(path);
  };

  const isAdmin = ADMIN_ROLES.includes(user?.role);
  const canUpload = DOCUMENT_MANAGER_ROLES.includes(user?.role);
  const canApprove = ["developer", "ministry_admin", "university_admin"].includes(user?.role);
  const canOCR = ["developer", "ministry_admin", "university_admin", "document_officer"].includes(user?.role);

  return (
    <CommandDialog open={open} onOpenChange={onOpenChange}>
      <CommandInput placeholder="Jump to pages, tools, or actions..." />
      <CommandList>
        <CommandEmpty>No matching commands found.</CommandEmpty>

        <CommandGroup heading="Workspace">
          <CommandItem onSelect={() => go("/")}>
            <Home className="mr-2 h-4 w-4 text-muted-foreground" />
            <span>Dashboard</span>
          </CommandItem>
          <CommandItem onSelect={() => go("/documents")}>
            <FileText className="mr-2 h-4 w-4 text-muted-foreground" />
            <span>Document Explorer</span>
          </CommandItem>
          <CommandItem onSelect={() => go("/ai-chat")}>
            <MessageSquare className="mr-2 h-4 w-4 text-muted-foreground" />
            <span>AI Policy Assistant</span>
          </CommandItem>
          <CommandItem onSelect={() => go("/bookmarks")}>
            <Star className="mr-2 h-4 w-4 text-muted-foreground" />
            <span>Bookmarks</span>
          </CommandItem>
          <CommandItem onSelect={() => go("/notes")}>
            <StickyNote className="mr-2 h-4 w-4 text-muted-foreground" />
            <span>My Notes</span>
          </CommandItem>
          {canUpload && (
            <CommandItem onSelect={() => go("/upload")}>
              <Upload className="mr-2 h-4 w-4 text-muted-foreground" />
              <span>Upload Document</span>
            </CommandItem>
          )}
        </CommandGroup>

        {(canApprove || canOCR) && (
          <>
            <CommandSeparator />
            <CommandGroup heading="Governance">
              {canApprove && (
                <CommandItem onSelect={() => go("/approvals")}>
                  <CheckCircle className="mr-2 h-4 w-4 text-muted-foreground" />
                  <span>Document Approvals</span>
                </CommandItem>
              )}
              {canOCR && (
                <CommandItem onSelect={() => go("/ocr-review")}>
                  <FileSearch className="mr-2 h-4 w-4 text-muted-foreground" />
                  <span>OCR Review</span>
                </CommandItem>
              )}
            </CommandGroup>
          </>
        )}

        {isAdmin && (
          <>
            <CommandSeparator />
            <CommandGroup heading="Administration">
              <CommandItem onSelect={() => go("/admin/users")}>
                <Users className="mr-2 h-4 w-4 text-muted-foreground" />
                <span>User Management</span>
              </CommandItem>
              <CommandItem onSelect={() => go("/admin/institutions")}>
                <Building2 className="mr-2 h-4 w-4 text-muted-foreground" />
                <span>Institutions</span>
              </CommandItem>
              <CommandItem onSelect={() => go("/admin/analytics")}>
                <BarChart3 className="mr-2 h-4 w-4 text-muted-foreground" />
                <span>Analytics</span>
              </CommandItem>
              <CommandItem onSelect={() => go("/admin/web-scraping")}>
                <Globe className="mr-2 h-4 w-4 text-muted-foreground" />
                <span>Web Scraping</span>
              </CommandItem>
              {user?.role === "developer" && (
                <CommandItem onSelect={() => go("/admin/system")}>
                  <Activity className="mr-2 h-4 w-4 text-muted-foreground" />
                  <span>System Health</span>
                </CommandItem>
              )}
            </CommandGroup>
          </>
        )}

        <CommandSeparator />
        <CommandGroup heading="Preferences">
          <CommandItem onSelect={() => go("/profile")}>
            <User className="mr-2 h-4 w-4 text-muted-foreground" />
            <span>Profile</span>
          </CommandItem>
          <CommandItem onSelect={() => go("/settings")}>
            <Settings className="mr-2 h-4 w-4 text-muted-foreground" />
            <span>Settings</span>
          </CommandItem>
          <CommandItem onSelect={() => go("/support")}>
            <HelpCircle className="mr-2 h-4 w-4 text-muted-foreground" />
            <span>Support</span>
          </CommandItem>
          <CommandItem
            onSelect={() => {
              toggleTheme();
              onOpenChange(false);
            }}
          >
            {theme === "dark" ? (
              <Sun className="mr-2 h-4 w-4 text-muted-foreground" />
            ) : (
              <Moon className="mr-2 h-4 w-4 text-muted-foreground" />
            )}
            <span>Switch to {theme === "dark" ? "Light" : "Dark"} Theme</span>
          </CommandItem>
        </CommandGroup>
      </CommandList>
    </CommandDialog>
  );
};
