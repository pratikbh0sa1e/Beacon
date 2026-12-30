import { useEffect, useState } from "react";
import {
  useAuthStore,
  SESSION_TIMEOUT_MS,
  WARNING_TIME_SECONDS,
} from "../../stores/authStore";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "../ui/dialog";
import { Button } from "../ui/button";
import { Clock, LogOut } from "lucide-react";

export const SessionWarningModal = () => {
  const { showSessionWarning, lastActivity, extendSession, logout } = useAuthStore();
  const [countdown, setCountdown] = useState(WARNING_TIME_SECONDS);

  useEffect(() => {
    if (!showSessionWarning) return;

    const computeRemaining = () => {
      if (!lastActivity) return WARNING_TIME_SECONDS;
      const msLeft = lastActivity + SESSION_TIMEOUT_MS - Date.now();
      return Math.max(0, Math.ceil(msLeft / 1000));
    };

    setCountdown(computeRemaining());
    const interval = setInterval(() => {
      const next = computeRemaining();
      setCountdown(next);
      if (next <= 0) {
        clearInterval(interval);
      }
    }, 1000);

    return () => clearInterval(interval);
  }, [showSessionWarning, lastActivity]);

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60);
    const secs = seconds % 60;
    return `${mins}:${secs.toString().padStart(2, "0")}`;
  };

  return (
    <Dialog open={showSessionWarning} onOpenChange={() => {}}>
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            <Clock className="h-5 w-5 text-warning" />
            Session Expiring Soon
          </DialogTitle>
          <DialogDescription>
            Your session will expire in{" "}
            <span className="font-mono font-semibold text-warning tabular-nums">
              {formatTime(countdown)}
            </span>{" "}
            due to inactivity. Would you like to stay logged in?
          </DialogDescription>
        </DialogHeader>
        <DialogFooter className="flex-col sm:flex-row gap-2">
          <Button
            variant="outline"
            onClick={() => logout("Logged out by user")}
            className="w-full sm:w-auto"
          >
            <LogOut className="h-4 w-4 mr-2" />
            Log Out
          </Button>
          <Button onClick={extendSession} className="w-full sm:w-auto">
            Stay Logged In
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
};
