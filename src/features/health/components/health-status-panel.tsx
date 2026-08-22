"use client";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useHealth } from "@/hooks/use-health";
import { Activity, Database, Server } from "lucide-react";

function StatusBadge({ value }: { value: string }) {
  const normalized = value.toLowerCase();
  const variant =
    normalized === "healthy" || normalized === "connected"
      ? "success"
      : normalized === "degraded"
        ? "warning"
        : "destructive";

  return <Badge variant={variant}>{value}</Badge>;
}

export function HealthStatusPanel() {
  const { data, isLoading, isError, error, refetch, isFetching } = useHealth();

  if (isLoading) {
    return (
      <Card>
        <CardHeader>
          <Skeleton className="h-6 w-40" />
          <Skeleton className="h-4 w-64" />
        </CardHeader>
        <CardContent className="space-y-3">
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-full" />
          <Skeleton className="h-4 w-3/4" />
        </CardContent>
      </Card>
    );
  }

  if (isError || !data) {
    return (
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Activity className="size-5" />
            Platform Health
          </CardTitle>
          <CardDescription>Unable to reach the backend API.</CardDescription>
        </CardHeader>
        <CardContent>
          <p className="text-destructive text-sm">
            {error instanceof Error ? error.message : "Unknown error"}
          </p>
          <button
            type="button"
            onClick={() => refetch()}
            className="text-primary mt-3 text-sm font-medium hover:underline"
          >
            Retry connection
          </button>
        </CardContent>
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Activity className="size-5" />
          Platform Health
          {isFetching ? (
            <span className="text-muted-foreground text-xs font-normal">Refreshing…</span>
          ) : null}
        </CardTitle>
        <CardDescription>
          Live status from FastAPI · {data.service} {data.version}
        </CardDescription>
      </CardHeader>
      <CardContent className="grid gap-4 sm:grid-cols-2">
        <div className="flex items-center justify-between rounded-lg border p-3">
          <div className="flex items-center gap-2 text-sm">
            <Server className="text-muted-foreground size-4" />
            API
          </div>
          <StatusBadge value={data.status} />
        </div>
        <div className="flex items-center justify-between rounded-lg border p-3">
          <div className="flex items-center gap-2 text-sm">
            <Database className="text-muted-foreground size-4" />
            Database
          </div>
          <StatusBadge value={data.database} />
        </div>
        <div className="flex items-center justify-between rounded-lg border p-3">
          <span className="text-sm">Redis</span>
          <StatusBadge value={data.redis} />
        </div>
        <div className="flex items-center justify-between rounded-lg border p-3">
          <span className="text-sm">Environment</span>
          <Badge variant="outline">{data.environment}</Badge>
        </div>
      </CardContent>
    </Card>
  );
}
