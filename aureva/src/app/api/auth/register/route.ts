import { register } from "@/lib/server/auth";
import { fail, handled, rateLimit, readBody } from "@/lib/server/http";
import { registerSchema } from "@/lib/validation";

export const POST = (request: Request) =>
  handled("register", async () => {
    const limited = rateLimit(request, "auth", 10);
    if (limited) return limited;
    const { data, response } = await readBody(request, registerSchema);
    if (response) return response;
    const user = await register(data.name, data.email, data.password);
    if (!user) {
      return fail(409, "An account already uses this email. Sign in instead.", {
        fields: { email: "An account already uses this email" },
      });
    }
    return Response.json({ user });
  });
