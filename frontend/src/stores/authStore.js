// stores/authStore.js - Unified Auth Store with accurate session & idle timeout management

import { create } from "zustand";
import { persist } from "zustand/middleware";
import { decodeToken } from "../utils/jwt";

export const SESSION_TIMEOUT_MS = 24 * 60 * 60 * 1000; // 24 hours
export const WARNING_TIME_MS = 10 * 60 * 1000; // 10 minutes before timeout
export const WARNING_TIME_SECONDS = Math.floor(WARNING_TIME_MS / 1000);

let _storageListenerBound = false;

const _clearLegacyKeys = () => {
  try {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
  } catch {
    // ignore storage errors
  }
};

export const useAuthStore = create(
  persist(
    (set, get) => ({
      token: null,
      user: null,
      isAuthenticated: false,
      sessionTimer: null,
      warningTimer: null,
      lastActivity: null,
      showSessionWarning: false,

      setAuth: (token, user) => {
        _clearLegacyKeys();
        const now = Date.now();
        set({
          token,
          user,
          isAuthenticated: true,
          lastActivity: now,
          showSessionWarning: false,
        });
        get().startSessionTimers(SESSION_TIMEOUT_MS);
      },

      logout: (reason) => {
        get().clearSessionTimers();
        _clearLegacyKeys();
        try {
          localStorage.removeItem("beacon-auth");
        } catch {
          // ignore
        }

        set({
          token: null,
          user: null,
          isAuthenticated: false,
          sessionTimer: null,
          warningTimer: null,
          lastActivity: null,
          showSessionWarning: false,
        });

        if (reason && typeof window !== "undefined") {
          import("sonner").then(({ toast }) => {
            toast.warning(reason);
          });
        }
      },

      updateUser: (userData) => {
        set((state) => ({
          user: state.user ? { ...state.user, ...userData } : userData,
        }));
      },

      setUser: (user) => {
        set({ user });
      },

      refreshUser: async () => {
        const token = get().token;
        if (!token) return;

        try {
          const response = await fetch(
            `${import.meta.env.VITE_API_URL || "http://localhost:8000"}/auth/me`,
            {
              headers: {
                Authorization: `Bearer ${token}`,
              },
            }
          );

          if (response.ok) {
            const userData = await response.json();
            get().setUser(userData);
          } else if (response.status === 401 || response.status === 403) {
            get().logout("Your session is no longer valid. Please sign in again.");
          }
        } catch (error) {
          console.error("Failed to refresh user data:", error);
        }
      },

      isApproved: () => get().user?.approved === true,
      hasRole: (role) => get().user?.role === role,
      hasAnyRole: (roles) => roles.includes(get().user?.role),

      updateActivity: () => {
        const state = get();
        // Do NOT silently dismiss the expiry warning on ambient activity;
        // user must explicitly click "Stay Logged In".
        if (!state.isAuthenticated || state.showSessionWarning) return;

        set({ lastActivity: Date.now() });
        state.startSessionTimers(SESSION_TIMEOUT_MS);
      },

      startSessionTimers: (remainingMs = SESSION_TIMEOUT_MS) => {
        get().clearSessionTimers();

        if (remainingMs <= 0) {
          get().logout("Session expired due to inactivity");
          return;
        }

        const warningDelay = remainingMs - WARNING_TIME_MS;
        let warningTimer = null;

        if (warningDelay <= 0) {
          set({ showSessionWarning: true });
        } else {
          warningTimer = setTimeout(() => {
            set({ showSessionWarning: true });
          }, warningDelay);
        }

        const sessionTimer = setTimeout(() => {
          get().logout("Session expired due to inactivity");
        }, remainingMs);

        set({ sessionTimer, warningTimer });
      },

      clearSessionTimers: () => {
        const { sessionTimer, warningTimer } = get();
        if (sessionTimer) clearTimeout(sessionTimer);
        if (warningTimer) clearTimeout(warningTimer);
        set({ sessionTimer: null, warningTimer: null });
      },

      extendSession: () => {
        const now = Date.now();
        set({ lastActivity: now, showSessionWarning: false });
        get().startSessionTimers(SESSION_TIMEOUT_MS);
      },

      initAuth: () => {
        // Cross-tab logout sync
        if (typeof window !== "undefined" && !_storageListenerBound) {
          _storageListenerBound = true;
          window.addEventListener("storage", (e) => {
            if (e.key === "beacon-auth" && !e.newValue && get().isAuthenticated) {
              get().logout();
            }
          });
        }

        // Single source of truth: persisted zustand state ("beacon-auth")
        const state = get();
        const token = state.token;
        const user = state.user;

        if (!token || !user) {
          _clearLegacyKeys();
          if (state.isAuthenticated) {
            get().logout();
          }
          return;
        }

        try {
          const decoded = decodeToken(token);
          if (!decoded || (decoded.exp && decoded.exp * 1000 <= Date.now())) {
            get().logout("Session expired. Please sign in again.");
            return;
          }

          // Respect persisted lastActivity instead of resetting on reload
          const last = state.lastActivity || Date.now();
          const idleMs = Date.now() - last;
          const remainingMs = Math.min(
            SESSION_TIMEOUT_MS - idleMs,
            decoded.exp ? decoded.exp * 1000 - Date.now() : SESSION_TIMEOUT_MS
          );

          if (remainingMs <= 0) {
            get().logout("Session expired due to inactivity");
            return;
          }

          set({
            token,
            user,
            isAuthenticated: true,
            lastActivity: last,
          });

          get().startSessionTimers(remainingMs);
          get().refreshUser();
        } catch (error) {
          console.error("Auth initialization error:", error);
          get().logout();
        }
      },
    }),
    {
      name: "beacon-auth",
      partialize: (state) => ({
        token: state.token,
        user: state.user,
        isAuthenticated: state.isAuthenticated,
        lastActivity: state.lastActivity,
      }),
    }
  )
);
