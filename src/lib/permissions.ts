import type { AuthUser } from "@/types/auth.types";

export function hasPermission(user: AuthUser | null, permission: string) {
  return Boolean(user?.roles.some((role) => role.name === "SUPER_ADMIN") || user?.permissions.includes(permission));
}

export function hasRole(user: AuthUser | null, role: string) {
  return Boolean(user?.roles.some((item) => item.name === role));
}