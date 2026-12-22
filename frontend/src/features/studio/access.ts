import type { Me } from "@/lib/api/types";

/** Plants whose processes this person works on. Studio is for IT only (role "MES engineer"); the
 *  API checks again on every call. */
export const studioPlants = (me: Me) => me.plants.filter((p) => p.permissions.edit_process === "do");
