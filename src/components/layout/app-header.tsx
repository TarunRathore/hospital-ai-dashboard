"use client";

import { env } from "@/config/env";
import { Activity } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { apiClient } from "@/lib/api-client";
import { hasPermission } from "@/lib/permissions";
import { useAuthStore } from "@/stores/auth.store";

export function AppHeader() {
  const router = useRouter();
  const { user, setUser } = useAuthStore();

  async function logout() {
    await apiClient("/api/v1/auth/logout", { method: "POST" }).catch(() => undefined);
    setUser(null);
    router.replace("/login");
  }

  return (
    <header className="border-b bg-background/80 backdrop-blur">
      <div className="mx-auto flex h-14 max-w-6xl items-center justify-between px-4 sm:px-6">
        <Link href="/" className="flex items-center gap-2 font-semibold">
          <Activity className="text-primary size-5" />
          {env.appName}
        </Link>
        <nav className="text-muted-foreground flex items-center gap-4 text-sm">
          {user && hasPermission(user, "reports.read") && <Link href="/">Reports</Link>}
          {user ? <Button variant="ghost" size="sm" onClick={logout}>Sign out</Button> : <Link href="/login">Sign in</Link>}
        </nav>
      </div>
    </header>
  );
}
