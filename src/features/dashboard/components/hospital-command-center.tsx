"use client";

import { useState } from "react";
import { Activity, ArrowDownRight, ArrowUpRight, BedDouble, CalendarDays, ClipboardList, DollarSign, FileClock, HeartPulse, Users } from "lucide-react";
import { Area, Bar, CartesianGrid, Cell, Line, Pie, PieChart, XAxis, YAxis, Tooltip, Legend, BarChart, LineChart, AreaChart } from "recharts";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { AnalyticsChart } from "@/features/dashboard/components/analytics-chart";
import { useDashboard } from "@/hooks/use-dashboard";
import type { DashboardFilters } from "@/types/dashboard.types";

const COLORS = ["#2563eb", "#0f766e", "#f59e0b", "#dc2626", "#7c3aed"];
const ranges = ["today", "yesterday", "7d", "30d", "month"] as const;

function datesFor(range: string): DashboardFilters {
  const today = new Date();
  const end = new Date(today);
  const start = new Date(today);
  if (range === "yesterday") { start.setDate(start.getDate() - 1); end.setDate(end.getDate() - 1); }
  if (range === "7d") start.setDate(start.getDate() - 6);
  if (range === "30d") start.setDate(start.getDate() - 29);
  if (range === "month") start.setDate(1);
  const format = (date: Date) => date.toISOString().slice(0, 10);
  return { start_date: format(start), end_date: format(end) };
}

function Kpi({ title, value, icon: Icon, tone }: { title: string; value: string | number; icon: typeof Activity; tone: string }) {
  return <Card><CardContent className="flex items-center justify-between p-5"><div><p className="text-muted-foreground text-xs font-medium uppercase tracking-wide">{title}</p><p className="mt-2 text-2xl font-semibold">{value}</p></div><div className={`rounded-lg p-3 ${tone}`}><Icon className="size-5" /></div></CardContent></Card>;
}

function ChartEmpty({ loading, data, children }: { loading: boolean; data: unknown[] | undefined; children: React.ReactNode }) {
  return <>{loading ? <div className="bg-muted h-full animate-pulse rounded" /> : data?.length ? children : <div className="text-muted-foreground flex h-full items-center justify-center text-sm">No data for this period</div>}</>;
}

export function HospitalCommandCenter() {
  const [range, setRange] = useState("today");
  const [filters, setFilters] = useState<DashboardFilters>(datesFor("today"));
  const queries = useDashboard(filters);
  const summary = queries.summary.data;
  const loading = queries.trends.isLoading;
  const money = (value: number | string | undefined) => `$${Number(value ?? 0).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`;
  const trendData = queries.trends.data ?? [];
  const insight = queries.insight.data;
  const departments = queries.departments.data ?? [];
  const occupancy = queries.occupancy.data ?? [];
  const revenue = queries.revenue.data ?? [];
  const status = queries.appointmentStatus.data ?? [];
  const onRange = (value: string) => { setRange(value); setFilters((current) => ({ ...datesFor(value), department_id: current.department_id })); };
  const onCustom = (key: "start_date" | "end_date", value: string) => setFilters((current) => ({ ...current, [key]: value }));

  return <div className="space-y-7">
    <div className="flex flex-col justify-between gap-4 lg:flex-row lg:items-end">
      <div><p className="text-primary text-xs font-semibold uppercase tracking-[0.18em]">Operations intelligence</p><h1 className="mt-2 text-3xl font-semibold tracking-tight">Hospital Command Center</h1><p className="text-muted-foreground mt-2">A live view of patient flow, capacity, care delivery, and revenue.</p></div>
      <div className="flex flex-wrap gap-2">{ranges.map((item) => <Button key={item} size="sm" variant={range === item ? "default" : "outline"} onClick={() => onRange(item)}>{item === "7d" ? "Last 7 days" : item === "30d" ? "Last 30 days" : item === "month" ? "This month" : item.charAt(0).toUpperCase() + item.slice(1)}</Button>)}</div>
    </div>
    <div className="flex flex-wrap items-end gap-3 rounded-xl border bg-card p-4"><label className="text-muted-foreground text-xs font-medium">From<input className="border-input bg-background mt-1 block h-9 rounded-md border px-3 text-sm" type="date" value={filters.start_date} onChange={(event) => { setRange("custom"); onCustom("start_date", event.target.value); }} /></label><label className="text-muted-foreground text-xs font-medium">To<input className="border-input bg-background mt-1 block h-9 rounded-md border px-3 text-sm" type="date" value={filters.end_date} onChange={(event) => { setRange("custom"); onCustom("end_date", event.target.value); }} /></label><label className="text-muted-foreground text-xs font-medium">Department<select className="border-input bg-background mt-1 block h-9 min-w-44 rounded-md border px-3 text-sm" value={filters.department_id ?? ""} onChange={(event) => setFilters((current) => ({ ...current, department_id: event.target.value || undefined }))}><option value="">All departments</option>{departments.map((item) => <option key={item.department_id} value={item.department_id}>{item.department}</option>)}</select></label>{summary?.seeded_data ? <Badge variant="warning" className="mb-2">Development seed data</Badge> : null}</div>
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4"><Kpi title="Total Patients" value={summary?.total_patients ?? 0} icon={Users} tone="bg-blue-100 text-blue-700" /><Kpi title="Today's Appointments" value={summary?.today_appointments ?? 0} icon={CalendarDays} tone="bg-teal-100 text-teal-700" /><Kpi title="Admissions" value={summary?.admissions ?? 0} icon={ClipboardList} tone="bg-amber-100 text-amber-700" /><Kpi title="Discharges" value={summary?.discharges ?? 0} icon={ArrowDownRight} tone="bg-emerald-100 text-emerald-700" /><Kpi title="Bed Occupancy" value={`${summary?.bed_occupancy ?? 0}%`} icon={BedDouble} tone="bg-indigo-100 text-indigo-700" /><Kpi title="Emergency Cases" value={summary?.emergency_cases ?? 0} icon={HeartPulse} tone="bg-red-100 text-red-700" /><Kpi title="Pending Lab Reports" value={summary?.pending_laboratory_reports ?? 0} icon={FileClock} tone="bg-orange-100 text-orange-700" /><Kpi title="Today's Revenue" value={money(summary?.today_revenue)} icon={DollarSign} tone="bg-green-100 text-green-700" /></div>
    <div className="grid gap-5 xl:grid-cols-2"><AnalyticsChart title="Patient visits trend" loading={loading} empty={!loading && !trendData.length}><ChartEmpty loading={loading} data={trendData}><LineChart data={trendData}><CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="date" /><YAxis /><Tooltip /><Line type="monotone" dataKey="visits" stroke="#2563eb" strokeWidth={3} dot={false} /></LineChart></ChartEmpty></AnalyticsChart><AnalyticsChart title="Admissions vs discharges" loading={loading} empty={!loading && !trendData.length}><BarChart data={trendData}><CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="date" /><YAxis /><Tooltip /><Legend /><Bar dataKey="admissions" fill="#f59e0b" radius={[3, 3, 0, 0]} /><Bar dataKey="discharges" fill="#0f766e" radius={[3, 3, 0, 0]} /></BarChart></AnalyticsChart><AnalyticsChart title="Department performance" loading={queries.departments.isLoading} empty={!departments.length}><BarChart data={departments}><CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="department" /><YAxis /><Tooltip /><Legend /><Bar dataKey="visits" fill="#2563eb" /><Bar dataKey="admissions" fill="#f59e0b" /></BarChart></AnalyticsChart><AnalyticsChart title="Bed occupancy" loading={queries.occupancy.isLoading} empty={!occupancy.length}><BarChart data={occupancy}><CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="department" /><YAxis unit="%" /><Tooltip /><Bar dataKey="occupancy_rate" fill="#0f766e" radius={[3, 3, 0, 0]} /></BarChart></AnalyticsChart><AnalyticsChart title="Revenue trend" loading={queries.revenue.isLoading} empty={!revenue.length}><AreaChart data={revenue}><CartesianGrid strokeDasharray="3 3" vertical={false} /><XAxis dataKey="date" /><YAxis /><Tooltip formatter={(value) => money(Number(value))} /><Area type="monotone" dataKey="revenue" stroke="#7c3aed" fill="#ddd6fe" /></AreaChart></AnalyticsChart><AnalyticsChart title="Appointment status distribution" loading={queries.appointmentStatus.isLoading} empty={!status.length}><PieChart><Pie data={status} dataKey="count" nameKey="status" cx="50%" cy="50%" outerRadius={90} label>{status.map((item, index) => <Cell key={item.status} fill={COLORS[index % COLORS.length]} />)}</Pie><Tooltip /></PieChart></AnalyticsChart></div>
    <Card className="border-primary/20 bg-primary/[0.03]"><CardHeader className="flex-row items-start justify-between"><div><CardTitle className="flex items-center gap-2"><Activity className="text-primary size-5" />AI Insights</CardTitle><CardDescription>Signals generated from the selected operational metrics.</CardDescription></div>{insight ? <Badge variant={insight.severity === "high" ? "destructive" : insight.severity === "medium" ? "warning" : "success"}>{insight.severity}</Badge> : null}</CardHeader><CardContent><p className="text-lg font-medium">{queries.insight.isLoading ? "Analyzing current activity..." : insight?.insight ?? "No significant changes detected for this period."}</p><div className="text-muted-foreground mt-3 flex flex-wrap items-center gap-4 text-xs"><span>Source: {insight?.source_metric ?? "admissions"}</span><span>{insight ? new Date(insight.timestamp).toLocaleString() : ""}</span></div><div className="mt-5 flex gap-2"><Button size="sm" variant="outline"><ArrowUpRight className="size-4" />View Details</Button><Button size="sm"><FileClock className="size-4" />Generate Report</Button></div></CardContent></Card>
  </div>;
}