import { logout } from "@/lib/server/auth";
import { guardWrite, handled } from "@/lib/server/http";

export const POST = (request: Request) =>
  handled("logout", async () => {
    const blocked = guardWrite(request);
    if (blocked) return blocked;
    await logout();
    return Response.json({ ok: true });
  });
