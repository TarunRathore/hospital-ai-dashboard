import { z } from "zod";

export const askAiSchema = z.object({
  question: z
    .string()
    .min(3, "Question must be at least 3 characters")
    .max(2000, "Question is too long"),
});

export type AskAiFormValues = z.infer<typeof askAiSchema>;
