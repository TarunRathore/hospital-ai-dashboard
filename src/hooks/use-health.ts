import { QUERY_KEYS } from "@/constants/routes";
import { healthService } from "@/services/health.service";
import { useQuery } from "@tanstack/react-query";

export function useHealth() {
  return useQuery({
    queryKey: QUERY_KEYS.health,
    queryFn: healthService.getStatus,
  });
}
