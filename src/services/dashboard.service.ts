import { apiClient } from "@/lib/api-client";
import type { DashboardFilters, DashboardInsight, DashboardSummary, DepartmentPerformance, OccupancyPoint, RevenuePoint, StatusPoint, TrendPoint } from "@/types/dashboard.types";

function query(filters: DashboardFilters) {
  const params = new URLSearchParams(filters);
  return `?${params.toString()}`;
}

export const dashboardService = {
  summary: (filters: DashboardFilters) => apiClient<DashboardSummary>(`/api/v1/dashboard/summary${query(filters)}`),
  trends: (filters: DashboardFilters) => apiClient<TrendPoint[]>(`/api/v1/dashboard/trends${query(filters)}`),
  departments: (filters: DashboardFilters) => apiClient<DepartmentPerformance[]>(`/api/v1/dashboard/departments${query(filters)}`),
  occupancy: (filters: DashboardFilters) => apiClient<OccupancyPoint[]>(`/api/v1/dashboard/occupancy${query(filters)}`),
  revenue: (filters: DashboardFilters) => apiClient<RevenuePoint[]>(`/api/v1/dashboard/revenue${query(filters)}`),
  appointmentStatus: (filters: DashboardFilters) => apiClient<StatusPoint[]>(`/api/v1/dashboard/appointment-status${query(filters)}`),
  insight: (filters: DashboardFilters) => apiClient<DashboardInsight>(`/api/v1/dashboard/insights${query(filters)}`),
};