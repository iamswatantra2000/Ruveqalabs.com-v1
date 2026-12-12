/** All copy for the ruveqalabs.com landing page, in one place.
 *  Product data is the canonical BRK-220 example and is labelled as an example on the page.
 *  Status words are honest: "Pilot" ships to pilot plants today, "Preview" is in the app behind
 *  a flag, "Roadmap" is designed but not built. Change them here when that changes. */

import type { Icon as PhosphorIcon } from "@phosphor-icons/react";

import { DOCS_LIVE } from "@/lib/docs-live";
import {
  BookOpenText,
  Brain,
  Camera,
  Certificate,
  ChartBar,
  ChartLineUp,
  ChatCircleText,
  ChatsCircle,
  ClipboardText,
  ClockCounterClockwise,
  Database,
  Factory,
  FileXls,
  Files,
  FlowArrow,
  Gauge,
  Lifebuoy,
  ListMagnifyingGlass,
  Package,
  Pulse,
  Robot,
  Scan,
  ShieldCheck,
  TreeStructure,
  Truck,
} from "@phosphor-icons/react/ssr";

/** Phosphor icons, drawn in the duotone weight inside <Glyph> (parts.tsx). */
export type GlyphIcon = PhosphorIcon;
/** "ai" tints a glyph Iris: only for things the AI does (Signal: Iris is AI-only). */
export type GlyphTone = "accent" | "ai";

export type Status = "Pilot" | "Preview" | "Roadmap";

export type MenuItem = {
  id: string;
  title: string;
  body: string;
  Icon: GlyphIcon;
  href: string;
  status?: Status;
  tone?: GlyphTone;
};

// ---- Products (the Quality suite) ------------------------------------------------------------
export const PRODUCTS: MenuItem[] = [
  { id: "ncr-8d", title: "NCRs and 8D reports", body: "Raise an NCR, trace the suspect range, get a cited 8D draft to sign.", Icon: ClipboardText, href: "#products", status: "Pilot" },
  { id: "spc-drift", title: "SPC drift warnings", body: "Flags a trend on any characteristic before it crosses a limit.", Icon: ChartLineUp, href: "#products", status: "Roadmap" },
  { id: "trace-qa", title: "Traceability Q&A", body: "Ask the MES in plain words. Every answer shows its record.", Icon: ChatCircleText, href: "#products", status: "Preview", tone: "ai" },
  { id: "oee", title: "Downtime and OEE analyzer", body: "Finds the stops that cost the most OEE, by line, shift and cause.", Icon: Gauge, href: "#products", status: "Roadmap" },
  { id: "supplier", title: "Supplier quality scoreboard", body: "PPM, NCRs and 8D response time for every supplier, on one board.", Icon: Truck, href: "#products", status: "Roadmap" },
  { id: "pfmea", title: "PFMEA gap finder", body: "Checks your PFMEA against real failures and shows what it misses.", Icon: ListMagnifyingGlass, href: "#products", status: "Roadmap" },
  { id: "handover", title: "AI shift handover", body: "A handover drafted from the shift's records, signed by the engineer.", Icon: ClockCounterClockwise, href: "#products", status: "Roadmap", tone: "ai" },
];

// ---- Solutions -------------------------------------------------------------------------------
export const SOLUTIONS: MenuItem[] = [
  { id: "quality", title: "Quality Intelligence", body: "Root cause, 8D and CAPA from MES evidence, so each defect is solved once.", Icon: ShieldCheck, href: "#solutions" },
  { id: "manufacturing", title: "Manufacturing Intelligence", body: "Process, genealogy and changes across lines and plants, in one view.", Icon: Factory, href: "#solutions" },
  { id: "production", title: "Production Intelligence", body: "Downtime, OEE and throughput explained, not just charted.", Icon: ChartBar, href: "#solutions" },
  { id: "agentic", title: "Agentic AI workflows", body: "Agents that trace, draft and chase follow-ups, and stop for a human at every decision.", Icon: FlowArrow, href: "#solutions", tone: "ai" },
  { id: "vision", title: "Vision AI", body: "Defect images from line cameras, classified and attached to the 8D as evidence.", Icon: Scan, href: "#solutions", tone: "ai" },
  { id: "rlabs", title: "RLabs AI", body: "Our manufacturing-tuned AI layer: math by code, words by AI, a source on every claim.", Icon: Brain, href: "#solutions", tone: "ai" },
];

// ---- Docs (real routes only; the rest are marked "Soon" and not linked) ---------------------
export type DocItem = Omit<MenuItem, "href" | "status"> & { href?: string };

const DOCS_ALL: DocItem[] = [
  { id: "tool", title: "Ruveqalabs tool docs", body: "Get started, raise an NCR, read the 8D.", Icon: BookOpenText, href: "/docs/product" },
  { id: "quality", title: "Quality docs", body: "8D, 5-Why, fishbone and problem statements.", Icon: Certificate, href: "/docs/quality" },
  { id: "mes", title: "MES docs", body: "What an MES records, genealogy and traceability.", Icon: Database, href: "/docs/mes" },
  { id: "vision", title: "Vision AI docs", body: "Cameras, defect images and evidence.", Icon: Camera, tone: "ai" },
  { id: "agentic", title: "Agentic AI docs", body: "How agents work and where people decide.", Icon: Robot, tone: "ai" },
];
/** Before launch every docs card is "Soon" (no link). */
export const DOCS: DocItem[] = DOCS_LIVE ? DOCS_ALL : DOCS_ALL.map((d) => ({ ...d, href: undefined }));

// ---- Help ------------------------------------------------------------------------------------
export const HELP: MenuItem[] = [
  { id: "faq", title: "FAQs", body: "Data, MES, AI, pricing and pilots.", Icon: Lifebuoy, href: "#faq" },
  { id: "security", title: "Security and data", body: "Read-only, where it runs, who sees what.", Icon: ShieldCheck, href: "#security" },
  { id: "talk", title: "Talk to us", body: "Ask for a demo on your own data.", Icon: ChatsCircle, href: "#book" },
];

export const NAV_GROUPS = [
  { id: "products", label: "Products" },
  { id: "solutions", label: "Solutions" },
  { id: "docs", label: "Docs" },
  { id: "help", label: "Help" },
] as const;
export type NavGroupId = (typeof NAV_GROUPS)[number]["id"];

export const TRUST = ["IATF 16949 ready", "Read-only to your MES", "India region or on-prem", "Starts with your Excel"];

export type Tone = "warning" | "success" | "info" | "danger";

// ---- Product showcase tabs (interactive screens) --------------------------------------------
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
    label: "NCRs and 8Ds",
    eyebrow: "React",
    title: "Root cause and 8D, with the evidence attached.",
    body: "Traces every suspect part, compares good and bad, scans for changes and drafts the 8D. Your engineer approves.",
    points: ["Genealogy from MES in seconds", "A source on every sentence", "Engineer signs, always"],
    link: "Ask for an 8D demo",
  },
  {
    id: "spc-drift",
    label: "SPC Drift",
    eyebrow: "Prevent",
    title: "See the drift before it's a defect.",
    body: "Watches every characteristic on the line and flags a trend before it crosses a limit.",
    points: ["Every characteristic, every shift", "Trends flagged before the limit", "Linked to the change that caused it"],
    link: "Join the SPC pilot",
  },
  {
    id: "ask-the-mes",
    label: "Traceability Q&A",
    eyebrow: "React",
    title: "Ask the MES. Get the record.",
    body: "Plain-language questions, answered from your MES with the row behind every number.",
    points: ["No SQL, no report requests", "The source row behind every number", "Read-only, row-level security"],
    link: "Try it on your data",
  },
  {
    id: "shift-handover",
    label: "Shift Handover",
    eyebrow: "Learn",
    title: "Every shift starts where the last one stopped.",
    body: "A handover drafted from the shift's records, signed by the engineer.",
    points: ["Drafted from the shift's records", "Open NCRs and holds on top", "Signed before it is sent"],
    link: "Join the handover pilot",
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
  answer: "On this page I answer the three examples. Ask for a demo to question your own MES.",
  sources: ["Example"],
};

// ---- How it works ----------------------------------------------------------------------------
export const STEPS = [
  { n: "01", title: "Connect", body: "Upload MES exports and past 8Ds, or connect read-only. No IT project on day one." },
  { n: "02", title: "Trace", body: "Genealogy finds every suspect part, lot, machine and operator in the range." },
  { n: "03", title: "Draft", body: "AI compares good and bad, finds what changed and drafts the 8D, a source on every sentence." },
  { n: "04", title: "Decide", body: "Your engineer edits, accepts and signs. Nothing leaves without a person." },
];

// ---- Works with your data --------------------------------------------------------------------
export const SOURCES: { label: string; Icon: GlyphIcon; tone?: GlyphTone }[] = [
  { label: "MES exports, Excel and CSV", Icon: FileXls },
  { label: "Any MES, read-only", Icon: Database },
  { label: "Genealogy and lot trace", Icon: TreeStructure },
  { label: "ERP and supplier data", Icon: Package },
  { label: "SPC, CMM and test rigs", Icon: Pulse },
  { label: "Line cameras (Vision AI)", Icon: Camera, tone: "ai" },
  { label: "Past 8Ds, PFMEA, control plans", Icon: Files },
];

export const ROLES = ["Quality engineers", "Quality heads", "Plant heads", "Process engineers", "Supplier quality"];

export const FEATURES = [
  { icon: "lock", title: "Read-only to your MES", body: "We read it, we never write to it. Row-level security for every plant." },
  { icon: "building", title: "Runs where you need it", body: "India region, a private cloud, or your own servers. No training on your data." },
  { icon: "upload", title: "Starts with your Excel", body: "Upload MES exports and past 8Ds on day one. Connectors come when you are ready." },
] as const;

// ---- FAQ -------------------------------------------------------------------------------------
export const FAQ: { q: string; a: string }[] = [
  {
    q: "What is Ruveqalabs?",
    a: "An AI quality analyst for automotive and engineering suppliers. It reads your MES data and past 8Ds, traces suspect parts, finds what changed and drafts the 8D with a source on every sentence. Your quality engineer reviews and signs.",
  },
  {
    q: "Do we have to replace our MES?",
    a: "No. Ruveqalabs sits beside your MES and only reads from it. You can start with Excel or CSV exports and connect directly later.",
  },
  {
    q: "Which MES and data sources do you work with?",
    a: "Any MES that can export to Excel or CSV works on day one. We add direct, read-only connectors for the systems our pilot plants use, plus ERP, SPC and CMM data and your past 8Ds and PFMEAs.",
  },
  {
    q: "Does the AI make the decisions?",
    a: "No. The AI drafts and cites; people decide. Every root cause, containment and 8D section stays a draft until an engineer edits, accepts and signs it, and every change is logged.",
  },
  {
    q: "Where is our data stored, and is it used to train AI?",
    a: "In the India region, in your private cloud, or on your own servers. Each plant's data is kept apart with row-level security, and it is never used to train models.",
  },
  {
    q: "Will it hold up in an IATF 16949 or customer audit?",
    a: "That is what it is built for. The 8D follows the standard disciplines, each claim links to the MES record behind it, and the audit trail shows who drafted, changed and approved every line.",
  },
  {
    q: "Which products can we use today?",
    a: "NCRs and 8D reports are open to pilot plants, and Traceability Q&A is in preview. SPC drift, OEE, the supplier scoreboard, the PFMEA gap finder and shift handover are on the roadmap, shaped with our pilot plants.",
  },
  {
    q: "How does a pilot start, and what does it cost?",
    a: "A pilot starts with one product line and your exports, and we run the first investigation with your team. Pricing is per plant; we share it on the demo call.",
  },
];

// ---- Footer ----------------------------------------------------------------------------------
export const FOOTER_COLUMNS: { title: string; links: { label: string; href: string }[] }[] = [
  { title: "Products", links: PRODUCTS.map((p) => ({ label: p.title, href: "#products" })) },
  { title: "Solutions", links: SOLUTIONS.map((s) => ({ label: s.title, href: "#solutions" })) },
  ...(DOCS_LIVE ? [{ title: "Docs", links: [...DOCS.filter((d) => d.href).map((d) => ({ label: d.title, href: d.href! })), { label: "All docs", href: "/docs" }] }] : []),
  { title: "Company", links: [{ label: "About", href: "/about" }, { label: "FAQs", href: "#faq" }, { label: "Security and data", href: "#security" }, { label: "Talk to us", href: "#book" }] },
];
