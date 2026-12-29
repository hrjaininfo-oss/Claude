import { db } from "@/lib/server/db";
import { handled, rateLimit, readBody } from "@/lib/server/http";
import { newsletterSchema } from "@/lib/validation";

export const POST = (request: Request) =>
  handled("newsletter", async () => {
    const limited = rateLimit(request, "newsletter", 8);
    if (limited) return limited;
    const { data, response } = await readBody(request, newsletterSchema);
    if (response) return response;
    await (await db()).execute({
      sql: "INSERT INTO subscribers (email, created_at) VALUES (?, ?) ON CONFLICT DO NOTHING",
      args: [data.email, Date.now()],
    });
    // Same answer whether or not the address was already on the list
    return Response.json({ ok: true });
  });
