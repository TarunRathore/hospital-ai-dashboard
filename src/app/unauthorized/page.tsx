import Link from "next/link";

export default function UnauthorizedPage() {
  return <main className="flex min-h-[70vh] flex-col items-center justify-center gap-3 text-center"><p className="text-muted-foreground text-sm">403</p><h1 className="text-2xl font-semibold">Access not authorized</h1><p className="text-muted-foreground">Your account does not have permission to view this page.</p><Link className="text-primary underline" href="/">Return to dashboard</Link></main>;
}