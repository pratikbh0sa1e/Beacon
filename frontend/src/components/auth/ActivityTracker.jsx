import { useEffect } from "react";
import { useAuthStore } from "../../stores/authStore";

export const ActivityTracker = () => {
  const { isAuthenticated, updateActivity } = useAuthStore();

  useEffect(() => {
    if (!isAuthenticated) return;

    // Only intentional user interactions (excludes passive mousemove)
    const events = ["mousedown", "keydown", "scroll", "touchstart", "click"];
    let activityTimeout;

    const handleActivity = () => {
      clearTimeout(activityTimeout);
      activityTimeout = setTimeout(() => {
        updateActivity();
      }, 1500);
    };

    events.forEach((event) => {
      window.addEventListener(event, handleActivity, { passive: true });
    });

    return () => {
      clearTimeout(activityTimeout);
      events.forEach((event) => {
        window.removeEventListener(event, handleActivity);
      });
    };
  }, [isAuthenticated, updateActivity]);

  return null;
};
