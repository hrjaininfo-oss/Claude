import { randomUUID } from "node:crypto";
import { db } from "@/lib/server/db";
import { handled, rateLimit, readBody } from "@/lib/server/http";
import { contactSchema } from "@/lib/validation";

export const POST = (request: Request) =>
  handled("contact", async () => {
    const limited = rateLimit(request, "contact", 5);
    if (limited) return limited;
    const { data, response } = await readBody(request, contactSchema);
    if (response) return response;
    await (await db()).execute({
      sql: "INSERT INTO messages (id, name, email, topic, message, created_at) VALUES (?, ?, ?, ?, ?, ?)",
      args: [randomUUID(), data.name, data.email, data.topic, data.message, Date.now()],
    });
    return Response.json({ ok: true });
  });
