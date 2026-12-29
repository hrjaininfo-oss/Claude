import { login } from "@/lib/server/auth";
import { fail, handled, rateLimit, readBody } from "@/lib/server/http";
import { loginSchema } from "@/lib/validation";

export const POST = (request: Request) =>
  handled("login", async () => {
    const limited = rateLimit(request, "auth", 10);
    if (limited) return limited;
    const { data, response } = await readBody(request, loginSchema);
    if (response) return response;
    const user = await login(data.email, data.password);
    return user ? Response.json({ user }) : fail(401, "That email and password do not match.");
  });
