import { API_ROUTES } from "@/constants/routes";
import { apiClient } from "@/lib/api-client";
import type { HealthStatus } from "@/types/api.types";

export const healthService = {
  getStatus: (): Promise<HealthStatus> => apiClient<HealthStatus>(API_ROUTES.health),
};
