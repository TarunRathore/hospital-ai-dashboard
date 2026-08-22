"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { apiClient } from "@/lib/api-client";

export default function ResetPasswordPage() {
  const [message, setMessage] = useState("");
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const token = new URLSearchParams(window.location.search).get("token");
    await apiClient("/api/v1/auth/reset-password", { method: "POST", body: { token, password: form.get("password") } });
    setMessage("Password updated. You can sign in now.");
  }
  return <main className="flex min-h-[70vh] items-center justify-center"><Card className="w-full max-w-md"><CardHeader><CardTitle>Choose a new password</CardTitle><CardDescription>Use at least eight characters.</CardDescription></CardHeader><CardContent><form className="space-y-4" onSubmit={submit}><Input name="password" type="password" minLength={8} required /><Button className="w-full">Update password</Button></form>{message && <p className="text-muted-foreground mt-4 text-sm">{message} <Link className="text-primary underline" href="/login">Sign in</Link></p>}</CardContent></Card></main>;
}