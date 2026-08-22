"use client";

import { useEffect, type ReactNode } from "react";
import { apiClient } from "@/lib/api-client";
import { useAuthStore } from "@/stores/auth.store";
import type { AuthUser } from "@/types/auth.types";

export function AuthProvider({ children }: { children: ReactNode }) {
  const setUser = useAuthStore((state) => state.setUser);
  const setLoading = useAuthStore((state) => state.setLoading);

  useEffect(() => {
    apiClient<AuthUser>("/api/v1/auth/me")
      .then(setUser)
      .catch(() => setUser(null))
      .finally(() => setLoading(false));
  }, [setLoading, setUser]);

  useEffect(() => {
    const refreshTimer = window.setInterval(() => {
      apiClient("/api/v1/auth/refresh", { method: "POST" }).catch(() => {
        setUser(null);
      });
    }, 15 * 60 * 1000);
    return () => window.clearInterval(refreshTimer);
  }, [setUser]);

  return children;
}