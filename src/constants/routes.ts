export const API_VERSION = "v1";

export const API_ROUTES = {
  health: `/api/${API_VERSION}/health`,
  askAi: `/api/${API_VERSION}/ai/ask`,
  reports: `/api/${API_VERSION}/reports`,
} as const;

export const APP_ROUTES = {
  home: "/",
  dashboard: "/dashboard",
  patients: "/patients",
  askAi: "/ask-ai",
} as const;

export const QUERY_KEYS = {
  health: ["health"] as const,
} as const;
