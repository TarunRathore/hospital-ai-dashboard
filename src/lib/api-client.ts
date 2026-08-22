import { env } from "@/config/env";
import type { ApiErrorResponse, ApiResponse } from "@/types/api.types";

export class ApiClientError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly code: string,
    public readonly details?: unknown,
  ) {
    super(message);
    this.name = "ApiClientError";
  }
}

type RequestOptions = Omit<RequestInit, "body"> & {
  body?: unknown;
};

export async function apiClient<T>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const { body, headers, ...rest } = options;

  const response = await fetch(`${env.apiUrl}${path}`, {
    ...rest,
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(typeof document !== "undefined" && document.cookie
        ? {
            "X-CSRF-Token":
              document.cookie
                .split("; ")
                .find((cookie) => cookie.startsWith("hospital_csrf="))
                ?.split("=")[1] ?? "",
          }
        : {}),
      ...headers,
    },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  const payload = (await response.json()) as ApiResponse<T>;

  if (!response.ok || !payload.success) {
    const errorPayload = payload as ApiErrorResponse;
    throw new ApiClientError(
      errorPayload.error?.message ?? "Request failed",
      response.status,
      errorPayload.error?.code ?? "UNKNOWN_ERROR",
      errorPayload.error?.details,
    );
  }

  return payload.data;
}
