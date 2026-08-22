export type AuthRole = { name: string };

export type AuthUser = {
  id: string;
  email: string;
  full_name: string;
  hospital_id: string | null;
  roles: AuthRole[];
  permissions: string[];
};