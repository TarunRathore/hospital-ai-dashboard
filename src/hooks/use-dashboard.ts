import { useQuery } from "@tanstack/react-query";
import { dashboardService } from "@/services/dashboard.service";
import type { DashboardFilters } from "@/types/dashboard.types";

export function useDashboard(filters: DashboardFilters) {
  const options = { staleTime: 60_000, retry: 1, refetchOnWindowFocus: false };
  const queryKey = ["dashboard", filters];
  return {
    summary: useQuery({ ...options, queryKey: [...queryKey, "summary"], queryFn: () => dashboardService.summary(filters) }),
    trends: useQuery({ ...options, queryKey: [...queryKey, "trends"], queryFn: () => dashboardService.trends(filters) }),
    departments: useQuery({ ...options, queryKey: [...queryKey, "departments"], queryFn: () => dashboardService.departments(filters) }),
    occupancy: useQuery({ ...options, queryKey: [...queryKey, "occupancy"], queryFn: () => dashboardService.occupancy(filters) }),
    revenue: useQuery({ ...options, queryKey: [...queryKey, "revenue"], queryFn: () => dashboardService.revenue(filters) }),
    appointmentStatus: useQuery({ ...options, queryKey: [...queryKey, "appointment-status"], queryFn: () => dashboardService.appointmentStatus(filters) }),
    insight: useQuery({ ...options, queryKey: [...queryKey, "insight"], queryFn: () => dashboardService.insight(filters) }),
  };
}