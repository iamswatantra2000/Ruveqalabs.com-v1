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
  FileText,
  FlowArrow,
  Gauge,
  Globe,
  Lifebuoy,
  LockKey,
  ListMagnifyingGlass,
  Package,
  Pulse,
  Robot,
  Scan,
  SealCheck,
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
  { id: "spc-drift", title: "SPC drift warnings", body: "Flags a creeping or jumping measurement after every load, before it crosses a limit.", Icon: ChartLineUp, href: "#products", status: "Preview" },
  { id: "trace-qa", title: "Traceability Q&A", body: "Ask the MES in plain words. Every answer shows its record.", Icon: ChatCircleText, href: "#products", status: "Preview", tone: "ai" },
  { id: "oee", title: "Downtime and OEE analyzer", body: "Finds the stops that cost the most OEE, by line, shift and cause.", Icon: Gauge, href: "#products", status: "Roadmap" },
  { id: "supplier", title: "Supplier quality scoreboard", body: "PPM, NCRs and 8D response time for every supplier, on one board.", Icon: Truck, href: "#products", status: "Roadmap" },
  { id: "pfmea", title: "PFMEA gap finder", body: "Checks your PFMEA against real failures and shows what it misses.", Icon: ListMagnifyingGlass, href: "#products", status: "Roadmap" },
  { id: "handover", title: "AI shift handover", body: "A handover drafted from the shift's records, signed by the engineer.", Icon: ClockCounterClockwise, href: "#products", status: "Roadmap", tone: "ai" },
];

// ---- Solutions -------------------------------------------------------------------------------
export const SOLUTIONS: MenuItem[] = [
  { id: "quality", title: "Quality Intelligence", body: "Root cause, 8D and CAPA from MES evidence, so each defect is solved once.", Icon: ShieldCheck, href: "#products" },
  { id: "manufacturing", title: "Manufacturing Intelligence", body: "Process, genealogy and changes across lines and plants, in one view.", Icon: Factory, href: "#products" },
  { id: "production", title: "Production Intelligence", body: "Downtime, OEE and throughput explained, not just charted.", Icon: ChartBar, href: "#products" },
  { id: "agentic", title: "Agentic AI workflows", body: "Agents that trace, draft and chase follow-ups, and stop for a human at every decision.", Icon: FlowArrow, href: "#products", tone: "ai" },
  { id: "vision", title: "Vision AI", body: "Defect images from line cameras, classified and attached to the 8D as evidence.", Icon: Scan, href: "#products", tone: "ai" },
  { id: "rlabs", title: "RLabs AI", body: "Our manufacturing-tuned AI layer: math by code, words by AI, a source on every claim.", Icon: Brain, href: "#products", tone: "ai" },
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

// ---- Landing v3 (Figma 128:416 desktop, 136:521 mobile; approved 21 Dec 2026) ---------------
// Copy is taken from Figma word for word. BRK-220 / NCR-MNS-2026-014 is the canonical example
// and is labelled as one wherever it appears. Short labels are the mobile frame's wording.

export const ANNOUNCEMENT = { long: "NCRs and 8D reports are open for pilot plants", short: "8D reports open for pilot plants" };

export const TRUST: { label: string; short: string; Icon: GlyphIcon }[] = [
  { label: "IATF 16949 ready", short: "IATF 16949 ready", Icon: SealCheck },
  { label: "Read-only to your MES", short: "Read-only to MES", Icon: LockKey },
  { label: "India region or on-prem", short: "India or on-prem", Icon: Globe },
  { label: "Starts with your Excel", short: "Starts with Excel", Icon: FileText },
];

export type Tone = "warning" | "success" | "info" | "danger";

// ---- 02 Product console ----------------------------------------------------------------------
export const CONSOLE_TABS = [
  { id: "8d-copilot", label: "NCRs and 8Ds" },
  { id: "spc-drift", label: "SPC drift" },
  { id: "ask-the-mes", label: "Traceability Q&A" },
  { id: "shift-handover", label: "Shift handover" },
] as const;

export const CALLOUTS = [
  { title: "Genealogy in seconds", body: "every suspect part, lot and die" },
  { title: "A source on every sentence", body: "click it to open the MES record", touch: "tap it to open the MES record" },
  { title: "Your engineer signs, always", body: "nothing leaves without a person" },
];

export const LADDER = ["D1 Team", "D2 Problem", "D3 Contain", "D4 Root cause", "D5 Fix", "D6 Verify", "D7 Prevent", "D8 Close"];

export const D4_DRAFT = [
  { text: "Press force on ST20 rose above the 195 kN USL from 20 Nov 21:55.", source: "MES · ST20 force · 21:55" },
  { text: "The rise starts with the die T-42 change on Line 3, night shift.", short: "The rise starts with the die T-42 change.", source: "Change log · die T-42" },
  { text: "529 of 1,246 parts in the range are above the limit; 14 have been returned.", source: "Genealogy · 3 lots", wideOnly: true },
];

// ---- 03 Quality suite ------------------------------------------------------------------------
export const D_STACK = [
  { label: "D1 Team", state: "signed" },
  { label: "D2 Problem", state: "signed" },
  { label: "D3 Containment", state: "signed" },
  { label: "D4 Root cause", state: "ai" },
  { label: "D5 Corrective action", state: "next" },
] as const;

export const COMING_NEXT = ["Downtime and OEE analyzer", "Supplier quality scoreboard", "PFMEA gap finder", "AI shift handover"];

// ---- 03b Quality agent promo -----------------------------------------------------------------
/** "Watch the agent" stays hidden until `video.src` is set (the film isn't made yet). */
export const AGENT = {
  chip: "New · Quality agent · Preview",
  title: "Meet your Quality agent.",
  body: "A dedicated AI agent for your plant. Ask about any lot, part, tool or dispatch in plain words, from any screen, and get an answer with its MES record attached.",
  cta: "Watch the agent",
  video: { src: "", poster: "", label: "The Quality agent answering questions about a lot, with the MES record attached" },
};

// ---- 04 One NCR, start to finish (the BRK-220 example) ---------------------------------------
export type StoryStep = { time: string; tag: string; title: string; body: string; mobileBody: string; state: "done" | "active" | "next" };
export const STORY: StoryStep[] = [
  { time: "21:55", tag: "01 · NCR", title: "Defect logged", body: "OP29 flags an edge defect on part 0417 at ST20.", mobileBody: "Operator flags an edge defect on part 0417 at ST20.", state: "done" },
  { time: "21:58", tag: "02 · TRACE", title: "1,246 parts traced", body: "Genealogy finds every suspect part, lot and die.", mobileBody: "Genealogy finds every suspect part and lot.", state: "done" },
  { time: "22:06", tag: "03 · DRAFT", title: "D4 drafted, with sources", body: "AI finds the die T-42 change and cites it.", mobileBody: "AI links the die T-42 change and the force rise.", state: "active" },
  { time: "22:31", tag: "04 · DECIDE", title: "Engineer signs", body: "Edits, accepts, signs. Only then is it sent.", mobileBody: "Edits, accepts, signs. Only then it is sent.", state: "next" },
];

// ---- 05 Before / with ------------------------------------------------------------------------
export const BY_HAND = ["Ask IT for MES reports, then wait", "Copy lot data into spreadsheets", "Guess which change mattered", "Write the 8D from memory"];
export const WITH_US = ["Genealogy traced straight from the MES", "Good and bad parts compared by code", "Every change in the range scanned", "8D drafted, a source on every line"];

// ---- 06 Works with your data (orbit) + security ----------------------------------------------
/** x/y: the pill's top-left inside the 760 × 760 orbit (Figma 133:691); end: where its spoke meets it. */
export const SOURCES: { label: string; short?: string; Icon: GlyphIcon; tone?: GlyphTone; x: number; y: number; end: [number, number] }[] = [
  { label: "MES exports, Excel and CSV", Icon: FileXls, x: 252.5, y: 97, end: [380, 120] },
  { label: "Any MES, read-only", Icon: Database, x: 543, y: 135.4, end: [663.7, 158.4] },
  { label: "Genealogy and lot trace", Icon: TreeStructure, x: 515, y: 402.1, end: [636.1, 425.1] },
  { label: "SPC, CMM and test rigs", Icon: Pulse, x: 179.1, y: 601.3, end: [291.1, 624.3] },
  { label: "ERP and supplier data", Icon: Package, x: 481, y: 651.9, end: [586.5, 674.9] },
  { label: "Past 8Ds, PFMEA, control plans", short: "Past 8Ds, PFMEA", Icon: Files, x: 7.4, y: 247.1, end: [144.4, 270.1] },
  { label: "Line cameras · Vision AI", Icon: Camera, tone: "ai", x: -69.8, y: 480.1, end: [41.7, 503.1] },
];

export const PILLARS: { title: string; body: string; Icon: GlyphIcon }[] = [
  { title: "Read-only to your MES", body: "We read it, we never write to it. Row-level security for every plant.", Icon: LockKey },
  { title: "Runs where you need it", body: "India region, a private cloud, or your own servers.", Icon: Globe },
  { title: "Audit-ready by design", body: "Every draft, edit and signature is logged. No training on your data.", Icon: ShieldCheck },
];

export const ROLES = ["Quality engineers", "Quality heads", "Plant heads", "Process engineers", "Supplier quality"];

// ---- How it works (the /about page still uses these four steps) -------------------------------
export const STEPS = [
  { n: "01", title: "Connect", body: "Upload MES exports and past 8Ds, or connect read-only. No IT project on day one." },
  { n: "02", title: "Trace", body: "Genealogy finds every suspect part, lot, machine and operator in the range." },
  { n: "03", title: "Draft", body: "AI compares good and bad, finds what changed and drafts the 8D, a source on every sentence." },
  { n: "04", title: "Decide", body: "Your engineer edits, accepts and signs. Nothing leaves without a person." },
];

// ---- 07 FAQ (Figma: six questions, the first open) ------------------------------------------
export const FAQ: { q: string; a: string }[] = [
  {
    q: "Do we have to replace our MES?",
    a: "No. Ruveqalabs sits beside your MES and only reads from it. Start with Excel or CSV exports and connect directly later.",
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
    a: "NCRs and 8D reports are open to pilot plants. Traceability Q&A, SPC drift warnings and the Quality agent are in preview. OEE, the supplier scoreboard, the PFMEA gap finder and shift handover come next, shaped with our pilot plants.",
  },
  {
    q: "How does a pilot start, and what does it cost?",
    a: "A pilot starts with one product line and your exports, and we run the first investigation with your team. Pricing is per plant; we share it on the demo call.",
  },
];

// ---- 08 CTA ----------------------------------------------------------------------------------
/** The reply time is a placeholder until Swatantra confirms it (handoff-v3.md, "Open"). */
export const CTA_NEXT = "We reply within 1 working day with a time for your call.";

// ---- 09 Footer -------------------------------------------------------------------------------
export const FOOTER_COLUMNS: { title: string; links: { label: string; href: string }[]; wideOnly?: boolean }[] = [
  {
    title: "Products",
    links: [
      { label: "NCRs and 8D reports", href: "#products" },
      { label: "Traceability Q&A", href: "#products" },
      { label: "SPC drift warnings", href: "#products" },
      { label: "Quality agent", href: "#agent" },
    ],
  },
  { title: "Solutions", wideOnly: true, links: SOLUTIONS.filter((s) => ["quality", "manufacturing", "production", "vision"].includes(s.id)).map((s) => ({ label: s.title, href: "#products" })) },
  ...(DOCS_LIVE ? [{ title: "Docs", wideOnly: true, links: [...DOCS.filter((d) => d.href).map((d) => ({ label: d.title, href: d.href! })), { label: "All docs", href: "/docs" }] }] : []),
  { title: "Company", links: [{ label: "About", href: "/about" }, { label: "FAQs", href: "#faq" }, { label: "Security and data", href: "#security" }, { label: "Talk to us", href: "#book" }] },
];
