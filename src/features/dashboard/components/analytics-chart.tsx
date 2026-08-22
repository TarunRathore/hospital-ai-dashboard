import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { ResponsiveContainer } from "recharts";
import type { ReactElement, ReactNode } from "react";

export function AnalyticsChart({ title, loading, empty, children }: { title: string; loading?: boolean; empty?: boolean; children: ReactNode }) {
  return <Card className="min-w-0"><CardHeader><CardTitle>{title}</CardTitle></CardHeader><CardContent className="h-72">{loading ? <Skeleton className="h-full w-full" /> : empty ? <div className="text-muted-foreground flex h-full items-center justify-center text-sm">No data for this period</div> : <ResponsiveContainer width="100%" height="100%">{children as ReactElement}</ResponsiveContainer>}</CardContent></Card>;
}