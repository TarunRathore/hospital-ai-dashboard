export type ApiMeta = {
  request_id?: string;
  timestamp?: string;
};

export type ApiSuccessResponse<T> = {
  success: true;
  data: T;
  message?: string;
  meta?: ApiMeta;
};

export type ApiErrorResponse = {
  success: false;
  error: {
    code: string;
    message: string;
    details?: unknown;
  };
  meta?: ApiMeta;
};

export type ApiResponse<T> = ApiSuccessResponse<T> | ApiErrorResponse;

export type HealthStatus = {
  status: string;
  service: string;
  version: string;
  environment: string;
  database: string;
  redis: string;
};

export type PlaceholderResponse = {
  feature: string;
  status: "not_implemented";
  message: string;
};
