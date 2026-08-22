import { ProtectedRoute } from "@/components/auth/protected-route";
import { HospitalCommandCenter } from "@/features/dashboard/components/hospital-command-center";

export default function HomePage() {
  return (
    <ProtectedRoute>
      <HospitalCommandCenter />
    </ProtectedRoute>
  );
}
