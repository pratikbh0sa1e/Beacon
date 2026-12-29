import React, { useState, useEffect } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  Bell,
  Menu,
  Moon,
  Sun,
  LogOut,
  User,
  Settings,
  Search,
} from "lucide-react";
import { useAuthStore } from "../../stores/authStore";
import { useThemeStore } from "../../stores/themeStore";
import { notificationAPI } from "../../services/api";
import { Button } from "../ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "../ui/dropdown-menu";
import { Sheet, SheetContent, SheetTrigger } from "../ui/sheet";
import { Avatar, AvatarFallback } from "../ui/avatar";
import { NotificationPanel } from "../notifications/NotificationPanel";

export const Header = ({ onMenuClick, onOpenCommand }) => {
  const { user, logout } = useAuthStore();
  const { theme, toggleTheme } = useThemeStore();
  const navigate = useNavigate();
  const [notificationOpen, setNotificationOpen] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    if (!user) return;
    let active = true;

    const fetchUnreadCount = async () => {
      try {
        const response = await notificationAPI.unreadCount();
        if (active) setUnreadCount(response.data.unread_count || 0);
      } catch {
        if (active) setUnreadCount(0);
      }
    };

    fetchUnreadCount();
    const interval = setInterval(fetchUnreadCount, 30000);
    return () => {
      active = false;
      clearInterval(interval);
    };
  }, [user]);

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const getInitials = (name) => {
    if (!name) return "U";
    return name
      .split(" ")
      .map((n) => n[0])
      .join("")
      .toUpperCase()
      .slice(0, 2);
  };

  const roleLabel = user?.role ? user.role.replace(/_/g, " ") : "user";

  return (
    <header className="sticky top-0 z-50 w-full h-14 border-b border-border bg-card/90 backdrop-blur-md">
      <div className="h-full w-full flex items-center justify-between gap-4 px-3 sm:px-5">
        {/* Left: Sidebar toggle + Brand */}
        <div className="flex items-center gap-2.5 min-w-0">
          <Button
            variant="ghost"
            size="icon"
            onClick={onMenuClick}
            aria-label="Toggle navigation sidebar"
            className="h-9 w-9 text-muted-foreground hover:text-foreground"
          >
            <Menu className="h-[18px] w-[18px]" />
          </Button>
          <Link to="/" className="flex items-center gap-2.5 group">
            <div className="h-8 w-8 rounded-md bg-primary flex items-center justify-center shadow-subtle transition-transform duration-150 group-hover:scale-[1.03]">
              <span className="font-heading text-sm font-bold text-primary-foreground tracking-tight">
                B
              </span>
            </div>
            <div className="hidden sm:flex items-baseline gap-2">
              <span className="font-heading text-base font-semibold tracking-tight text-foreground">
                BEACON
              </span>
              <span className="hidden md:inline font-mono text-[10px] uppercase tracking-wider text-muted-foreground border border-border rounded px-1.5 py-0.5">
                Policy AI
              </span>
            </div>
          </Link>
        </div>

        {/* Center: Global Command Palette Trigger */}
        <div className="flex-1 max-w-md hidden sm:flex justify-center">
          <button
            type="button"
            onClick={onOpenCommand}
            className="w-full max-w-sm h-9 px-3 flex items-center justify-between gap-2 rounded-md border border-border bg-background/80 hover:bg-surface-hover text-sm text-muted-foreground transition-colors"
            aria-label="Open command palette"
          >
            <span className="flex items-center gap-2 truncate">
              <Search className="h-3.5 w-3.5 flex-shrink-0" />
              <span className="truncate">Search pages &amp; actions...</span>
            </span>
            <kbd className="hidden md:inline-flex items-center gap-0.5 rounded border border-border bg-card px-1.5 py-0.5 font-mono text-[10px] font-medium text-muted-foreground">
              Ctrl K
            </kbd>
          </button>
        </div>

        {/* Right: Actions */}
        <div className="flex items-center gap-1.5">
          <Button
            variant="ghost"
            size="icon"
            onClick={onOpenCommand}
            className="sm:hidden h-9 w-9 text-muted-foreground"
            aria-label="Search"
          >
            <Search className="h-[18px] w-[18px]" />
          </Button>

          <Button
            variant="ghost"
            size="icon"
            onClick={toggleTheme}
            className="h-9 w-9 text-muted-foreground hover:text-foreground"
            aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} mode`}
          >
            {theme === "dark" ? (
              <Sun className="h-[18px] w-[18px]" />
            ) : (
              <Moon className="h-[18px] w-[18px]" />
            )}
          </Button>

          <Sheet open={notificationOpen} onOpenChange={setNotificationOpen}>
            <SheetTrigger asChild>
              <Button
                variant="ghost"
                size="icon"
                className="relative h-9 w-9 text-muted-foreground hover:text-foreground"
                aria-label="Notifications"
              >
                <Bell className="h-[18px] w-[18px]" />
                {unreadCount > 0 && (
                  <span className="absolute top-1.5 right-1.5 flex h-2 w-2">
                    <span className="absolute inline-flex h-full w-full rounded-full bg-destructive opacity-75 animate-ping" />
                    <span className="relative inline-flex h-2 w-2 rounded-full bg-destructive" />
                  </span>
                )}
              </Button>
            </SheetTrigger>
            <SheetContent side="right" className="p-0 w-auto">
              <NotificationPanel onClose={() => setNotificationOpen(false)} />
            </SheetContent>
          </Sheet>

          <div className="h-5 w-px bg-border mx-1 hidden sm:block" />

          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button
                variant="ghost"
                className="h-9 px-2 gap-2.5 rounded-md hover:bg-surface-hover"
              >
                <Avatar className="h-7 w-7 border border-border">
                  <AvatarFallback className="bg-primary/10 text-primary text-xs font-semibold">
                    {getInitials(user?.name || user?.email)}
                  </AvatarFallback>
                </Avatar>
                <div className="hidden md:flex flex-col items-start leading-tight">
                  <span className="text-xs font-medium text-foreground truncate max-w-[120px]">
                    {user?.name || "User"}
                  </span>
                  <span className="font-mono text-[10px] text-muted-foreground capitalize">
                    {roleLabel}
                  </span>
                </div>
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-56">
              <DropdownMenuLabel className="font-normal">
                <div className="flex flex-col space-y-1">
                  <p className="text-sm font-medium text-foreground">
                    {user?.name || "User"}
                  </p>
                  <p className="text-xs text-muted-foreground truncate">
                    {user?.email}
                  </p>
                  <span className="font-mono text-[10px] uppercase tracking-wide text-primary bg-primary/10 rounded px-1.5 py-0.5 w-fit mt-1">
                    {roleLabel}
                  </span>
                </div>
              </DropdownMenuLabel>
              <DropdownMenuSeparator />
              <DropdownMenuItem onClick={() => navigate("/profile")}>
                <User className="mr-2 h-4 w-4" />
                <span>Profile</span>
              </DropdownMenuItem>
              <DropdownMenuItem onClick={() => navigate("/settings")}>
                <Settings className="mr-2 h-4 w-4" />
                <span>Settings</span>
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuItem
                onClick={handleLogout}
                className="text-destructive focus:text-destructive"
              >
                <LogOut className="mr-2 h-4 w-4" />
                <span>Sign out</span>
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </div>
    </header>
  );
};
