"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiClient } from "@/lib/api-client";

export default function ForgotPasswordPage() {
  const [message, setMessage] = useState("");
  const [token, setToken] = useState("");
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const data = await apiClient<{ accepted: boolean; development_token?: string }>("/api/v1/auth/forgot-password", { method: "POST", body: { email: form.get("email") } });
    setToken(data.development_token ?? "");
    setMessage("If that account exists, reset instructions have been sent.");
  }
  return <main className="flex min-h-[70vh] items-center justify-center"><Card className="w-full max-w-md"><CardHeader><CardTitle>Reset your password</CardTitle><CardDescription>We will send a time-limited reset link.</CardDescription></CardHeader><CardContent><form className="space-y-4" onSubmit={submit}><Input name="email" type="email" placeholder="you@hospital.org" required /><Button className="w-full">Send reset instructions</Button></form>{message && <p className="text-muted-foreground mt-4 text-sm">{message}</p>}{token && <Link className="text-primary mt-2 block text-sm underline" href={`/reset-password?token=${encodeURIComponent(token)}`}>Continue to reset password</Link>}<Link className="text-primary mt-4 block text-center text-sm underline" href="/login">Back to sign in</Link></CardContent></Card></main>;
}