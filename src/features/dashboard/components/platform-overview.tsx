import { env } from "@/config/env";
import { BrainCircuit, Building2, Stethoscope } from "lucide-react";

const pillars = [
  {
    title: "Hospital Operations",
    description: "Patients, admissions, beds, appointments, and billing in one modular platform.",
    icon: Building2,
  },
  {
    title: "Clinical Workflows",
    description: "Laboratory orders, prescriptions, and department-level coordination.",
    icon: Stethoscope,
  },
  {
    title: "Ask Hospital AI",
    description: "Natural-language analytics, automated reports, and operational insights.",
    icon: BrainCircuit,
  },
];

export function PlatformOverview() {
  return (
    <section className="space-y-6">
      <div>
        <p className="text-primary text-sm font-medium tracking-wide uppercase">
          Foundation Phase
        </p>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">
          {env.appName} Management Platform
        </h1>
        <p className="text-muted-foreground mt-3 max-w-2xl text-base leading-relaxed">
          Production-ready architecture for a multi-role hospital SaaS with AI-powered
          reporting. Business features are intentionally deferred — this phase establishes
          scalable frontend, backend, and infrastructure layers.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        {pillars.map((pillar) => (
          <article
            key={pillar.title}
            className="bg-card rounded-xl border p-5 shadow-sm"
          >
            <pillar.icon className="text-primary mb-3 size-5" />
            <h2 className="font-medium">{pillar.title}</h2>
            <p className="text-muted-foreground mt-2 text-sm leading-relaxed">
              {pillar.description}
            </p>
          </article>
        ))}
      </div>
    </section>
  );
}
