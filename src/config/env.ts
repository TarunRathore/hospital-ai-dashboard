export const env = {
  apiUrl: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000",
  appName: process.env.NEXT_PUBLIC_APP_NAME ?? "Hospital AI",
  appEnv: process.env.NEXT_PUBLIC_APP_ENV ?? "development",
} as const;

export const isProduction = env.appEnv === "production";
