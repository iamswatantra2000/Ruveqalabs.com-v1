/** Browsers still list some zones under an old name; the server stores the current one. */
const RENAMED: Record<string, string> = {
  "Africa/Asmera": "Africa/Asmara",
  "America/Buenos_Aires": "America/Argentina/Buenos_Aires",
  "America/Catamarca": "America/Argentina/Catamarca",
  "America/Cordoba": "America/Argentina/Cordoba",
  "America/Godthab": "America/Nuuk",
  "America/Indianapolis": "America/Indiana/Indianapolis",
  "America/Jujuy": "America/Argentina/Jujuy",
  "America/Louisville": "America/Kentucky/Louisville",
  "America/Mendoza": "America/Argentina/Mendoza",
  "Asia/Calcutta": "Asia/Kolkata",
  "Asia/Katmandu": "Asia/Kathmandu",
  "Asia/Rangoon": "Asia/Yangon",
  "Asia/Saigon": "Asia/Ho_Chi_Minh",
  "Atlantic/Faeroe": "Atlantic/Faroe",
  "Europe/Kiev": "Europe/Kyiv",
};

export const city = (zone: string) => zone.split("/").at(-1)!.replace(/_/g, " ");

/** Every place by its city, A to Z, so typing a city in the list finds it. */
export function zoneChoices(current: string): string[] {
  const all = new Set(Intl.supportedValuesOf("timeZone").map((z) => RENAMED[z] ?? z));
  all.add(current);
  return [...all].filter((z) => z.includes("/")).sort((a, b) => city(a).localeCompare(city(b)));
}
