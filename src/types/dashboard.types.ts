export type DashboardFilters = { start_date: string; end_date: string; department_id?: string };
export type DashboardSummary = { total_patients: number; today_appointments: number; admissions: number; discharges: number; bed_occupancy: number; emergency_cases: number; pending_laboratory_reports: number; today_revenue: number; seeded_data?: boolean };
export type TrendPoint = { date: string; visits: number; admissions: number; discharges: number; revenue: number };
export type DepartmentPerformance = { department_id: string; department: string; visits: number; admissions: number; discharges: number };
export type OccupancyPoint = { department: string; total_beds: number; occupied_beds: number; occupancy_rate: number };
export type RevenuePoint = { date: string; revenue: number };
export type StatusPoint = { status: string; count: number };
export type DashboardInsight = { insight: string; severity: string; timestamp: string; source_metric: string };