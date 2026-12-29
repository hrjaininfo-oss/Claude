import { currentUser } from "@/lib/server/auth";
import { handled } from "@/lib/server/http";
import { ordersForUser } from "@/lib/server/orders";

export const GET = () =>
  handled("account", async () => {
    const user = await currentUser();
    if (!user) return Response.json({ user: null, orders: [] });
    return Response.json({ user, orders: await ordersForUser(user.id) });
  });
