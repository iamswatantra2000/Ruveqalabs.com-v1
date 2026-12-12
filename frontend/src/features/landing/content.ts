/** All copy for landing v2, in one place (Figma "Landing v2" + squad-room rulings).
 *  Product data is the canonical BRK-220 example and is labelled as an example on the page. */

export const NAV_LINKS = [
  { id: "product", label: "Product" },
  { id: "solutions", label: "Solutions" },
  { id: "security", label: "Security" },
  { id: "how", label: "How it works" },
  { id: "resources", label: "Resources" },
] as const;

/** Route link (not a section anchor), shown in the nav only to signed-in visitors. */
export const DOCS_LINK = { href: "/docs", label: "Docs" } as const;

export const TRUST = ["IATF 16949 ready", "Read-only to your MES", "India region or on-prem", "Starts with your Excel"];

export type Tone = "warning" | "success" | "info" | "danger";

export type Tab = {
  id: string;
  label: string;
  eyebrow: string;
  title: string;
  body: string;
  points: string[];
  link: string;
};

export const TABS: Tab[] = [
  {
    id: "8d-copilot",
    label: "8D Copilot",
    eyebrow: "React",
    title: "Root cause and 8D, with the evidence attached.",
    body: "Traces every suspect part, compares good and bad, scans for changes and drafts the 8D. Your engineer approves.",
    points: ["Genealogy from MES in seconds", "A source on every sentence", "Engineer signs, always"],
    link: "Explore 8D Copilot",
  },
  {
    id: "spc-drift",
    label: "SPC Drift",
    eyebrow: "Prevent",
    title: "See the drift before it's a defect.",
    body: "Watches every characteristic on the line and flags a trend before it crosses a limit.",
    points: ["Every characteristic, every shift", "Trends flagged before the limit", "Linked to the change that caused it"],
    link: "Explore SPC Drift",
  },
  {
    id: "ask-the-mes",
    label: "Ask the MES",
    eyebrow: "React",
    title: "Ask the MES. Get the record.",
    body: "Plain-language questions, answered from your MES with the row behind every number.",
    points: ["No SQL, no report requests", "The source row behind every number", "Read-only, row-level security"],
    link: "Explore Ask the MES",
  },
  {
    id: "shift-handover",
    label: "Shift Handover",
    eyebrow: "Learn",
    title: "Every shift starts where the last one stopped.",
    body: "A handover drafted from the shift's records, signed by the engineer.",
    points: ["Drafted from the shift's records", "Open NCRs and holds on top", "Signed before it is sent"],
    link: "Explore Shift Handover",
  },
];

export type AskExample = { question: string; answer: string; sources: string[] };

export const ASK_EXAMPLES: AskExample[] = [
  {
    question: "Who ran ST20 last night?",
    answer:
      "ST20 on Line 3 ran the night shift with die T-42. Inspector OP29 logged the first defect at 21:55 on 20 Nov.",
    sources: ["MES · ST20 shift log", "QC · OP29 · 21:55"],
  },
  {
    question: "Lots used on BRK-220",
    answer:
      "BRK-220 on Line 3 used die T-42 from 20 Nov 21:55. 1,246 parts are suspect, 529 are above the 195 kN USL and 14 have been returned.",
    sources: ["MES · genealogy", "NCR-MNS-2026-014"],
  },
  {
    question: "Top stops this week",
    answer: "ST20 press on Line 3 tops the list: the hold after 20 Nov 21:55 for NCR-MNS-2026-014.",
    sources: ["MES · downtime", "NCR-MNS-2026-014"],
  },
];

export const ASK_FALLBACK: AskExample = {
  question: "",
  answer: "In this preview I answer the three examples. Book a demo to ask your own MES.",
  sources: ["Preview"],
};

export const FEATURES = [
  { icon: "lock", title: "Read-only to your MES", body: "We read it, we never write to it. Row-level security for every plant." },
  { icon: "building", title: "Runs where you need it", body: "India region, a private cloud, or your own servers. No training on your data." },
  { icon: "upload", title: "Starts with your Excel", body: "Upload MES exports and past 8Ds on day one. Connectors come when you are ready." },
] as const;

export const FOOTER_COLUMNS = [
  { title: "Product", links: ["8D Copilot", "SPC Drift", "Ask the MES", "Shift Handover", "PFMEA Gap Finder"] },
  { title: "Solutions", links: ["Quality engineers", "Quality heads", "Plant heads", "Suppliers to OEMs"] },
  { title: "Company", links: ["About", "Careers", "Contact", "Press"] },
  { title: "Trust", links: ["Security", "Privacy", "Terms", "DPA"] },
];
