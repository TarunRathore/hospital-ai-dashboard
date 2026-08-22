"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiClient } from "@/lib/api-client";
import { useAuthStore } from "@/stores/auth.store";
import type { AuthUser } from "@/types/auth.types";

export default function LoginPage() {
  const router = useRouter();
  const setUser = useAuthStore((state) => state.setUser);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    const form = new FormData(event.currentTarget);
    try {
      const user = await apiClient<AuthUser>("/api/v1/auth/login", {
        method: "POST",
        body: { email: form.get("email"), password: form.get("password") },
      });
      setUser(user);
      const nextPath = new URLSearchParams(window.location.search).get("next");
      router.replace(nextPath ?? "/");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to sign in");
    } finally {
      setBusy(false);
    }
  }

  return <main className="flex min-h-[70vh] items-center justify-center"><Card className="w-full max-w-md"><CardHeader><CardTitle>Sign in</CardTitle><CardDescription>Access the Hospital AI platform securely.</CardDescription></CardHeader><CardContent><form className="space-y-4" onSubmit={submit}><Input name="email" type="email" placeholder="you@hospital.org" required /><Input name="password" type="password" placeholder="Password" minLength={8} required />{error && <p className="text-destructive text-sm">{error}</p>}<Button className="w-full" disabled={busy}>{busy ? "Signing in..." : "Sign in"}</Button><Link className="text-primary block text-center text-sm underline-offset-4 hover:underline" href="/forgot-password">Forgot your password?</Link></form></CardContent></Card></main>;
}