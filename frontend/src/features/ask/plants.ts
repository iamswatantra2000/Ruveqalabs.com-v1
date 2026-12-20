import type { Me } from "@/lib/api/types";

/** The plants whose records this person can ask about. */
export const askPlants = (me: Me) => me.plants.filter((p) => p.permissions.ask_mes === "do").map(({ id, name }) => ({ id, name }));
