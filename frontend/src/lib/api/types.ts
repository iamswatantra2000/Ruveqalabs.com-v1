/** Response shapes of the FastAPI app (the schemas.py of each backend module). Keep in step by hand
 *  until the OpenAPI client is generated. */

export type Access = "do" | "view";

export type Plant = {
  id: string;
  code: string;
  name: string;
  time_zone: string;
  roles: string[];
  permissions: Record<string, Access>;
};

export type Me = {
  user: { id: string; display_name: string; email: string | null; employee_id: string | null };
  tenant: { id: string; slug: string; name: string };
  plants: Plant[];
  session: { device_type: string; signed_with: string; created_at: string };
};

// ---- People and Employee IDs (backend/app/modules/identity/schemas.py) ----------------------

export type Person = {
  id: string;
  display_name: string;
  email: string | null;
  /** The company badge number, not the sign-in ID. */
  employee_id: string | null;
  state: string;
  plants: { plant_id: string; plant_code: string; roles: string[] }[];
  /** Last 4 characters of the sign-in Employee ID; null when none was issued. */
  login_id_hint: string | null;
  login_id_issued_at: string | null;
};

export type People = { items: Person[] };

/** Shown once, to the admin who issued it. */
export type IssuedEmployeeId = { user_id: string; employee_id: string; hint: string; issued_at: string };

// ---- Plant settings (backend/app/modules/masterdata/schemas.py, ADR-015) ---------------------

export type PlaceMeaning = "stock" | "customer" | "scrapped";
export type ProcessLimit = { id: string; part_no: string; station: string; parameter: string; unit: string | null; low: number | null; high: number | null };
export type PlantSettings = {
  plant_id: string;
  plant_name: string;
  time_zone: string;
  time_zone_locked: boolean;
  /** Null meaning or name: nobody has explained it yet. Those come first. */
  locations: { name: string; meaning: PlaceMeaning | null; parts: number }[];
  defects: { code: string; name: string | null; parts: number }[];
  limits: ProcessLimit[];
  serial_example: string | null;
  staff_id_example: string | null;
  parts: string[];
  measured: { station: string; parameter: string; unit: string | null }[];
};
export type NewNames = { locations: number; defects: number };
export type DefectChoice = { code: string; name: string | null };

export type NcrStatus = "draft" | "investigating" | "contained" | "drafting" | "in_review" | "approved" | "closed" | (string & {});

export type Ncr = {
  id: string;
  number: string;
  title: string;
  status: NcrStatus;
  plant_id: string;
  plant_code: string;
  /** The plant's IANA time zone; show every time of this NCR in it. */
  time_zone: string;
  customer: string | null;
  complaint_ref: string | null;
  part_no: string | null;
  line: string | null;
  defect_code: string | null;
  /** What the plant calls it; null until someone names the code. */
  defect_name: string | null;
  /** Affected serials on the NCR (returned or reported). */
  returned: number;
  created_by: string;
  created_at: string;
  contained_at: string | null;
  submitted_by: string | null;
  /** When the customer wants the 8D (a plain date). */
  due_on: string | null;
  /** The due date has passed and the 8D isn't approved. */
  late: boolean;
  /** The supplier a person marked as the cause; never set by the app. */
  supplier_code?: string | null;
};

/** GET /ncrs/late, most days late first. `action_id` is null when the 8D itself is late. */
export type LateItem = {
  ncr_id: string;
  number: string;
  ncr_title: string;
  title: string;
  due_on: string;
  days_late: number;
  action_id: string | null;
  owner: string | null;
  has_email: boolean;
  reminded_at: string | null;
};

export type NcrList = { items: Ncr[]; limit: number };

/** GET /ncrs/pulse: plant numbers for the Quality Intelligence dashboard (ncr/schemas.py PulseOut). */
export type Pulse = {
  open: number;
  raised_this_week: number;
  /** NCRs raised per week, 8 weeks, oldest first. */
  raised_weekly: number[];
  /** NCRs still in draft or investigating. */
  not_contained: number;
  parts_to_sort: number;
  parts_to_sort_ncr: string | null;
  median_days_to_close: number | null;
  closed_90d: number;
  complaints_30d: number;
  escaped_items_30d: number;
};

// ---- Traceability Q&A (backend/app/modules/ask/schemas.py, ADR-016) ---------------------------

export type AskQuestion = "lot_used" | "history" | "tool_parts" | "tool_changes" | "failures" | "dispatch";
type AskPlant = { plant_name: string; time_zone: string; data_from: string | null; data_to: string | null };
export type AskDefect = { code: string; name: string | null };
export type AskStart = AskPlant & {
  /** One per question the plant has records for, with a value from its own data. For failures the
   *  value is a day, "2026-11-21", or empty when nothing has failed. */
  examples: { question: AskQuestion; label: string; value: string }[];
  defects: AskDefect[];
  /** False: AI is off, so only the six questions can be picked. */
  typing: boolean;
};
/** How a typed question was read. `question` null: it can't be answered. `need`: ask back first. */
export type AskRead = { question: AskQuestion | "quality" | null; value: string; from: string | null; to: string | null; need: "value" | "days" | null; /** No days were typed, so these are the latest with data. */ latest?: boolean; next: AskNext[]; talk?: AskTalk | null; say?: string[] };
/** Small talk the agent answers: a greeting, thanks, a complaint about an answer. */
export type AskTalk = "hello" | "how" | "thanks" | "bye" | "ok" | "about" | "sorry";
/** A question that works, ready to look up without AI. */
export type AskNext = { text: string; question: AskQuestion | "quality"; value: string; from: string | null; to: string | null };
export type AskSuggestion = { label: string; value: string };
export type AskChat = { id: string; title: string; updated_at: string };
export type AskTurn = { n: number; text: string; outcome: "done" | "need" | "cant"; read: AskRead | null; answer: AskAnswer | AskTold | null; asked_at: string };
/** An answer about quality: sentences written by AI, each resting on sources our code checked. */
export type AskTold = {
  status: "answered" | "nothing";
  about: string;
  lines: { text: string; cites: string[] }[];
  sources: AskSource[];
  /** Sentences dropped because their source didn't hold them up. */
  left_out: number;
  next: AskNext[];
};
/** `ref`: the NCR's id, the guide's address, or for "trace" which question shows the records. */
export type AskSource = { id: string; kind: "ncr" | "list" | "late" | "guide" | "trace" | "general"; label: string; ref: string };
export type AskRow = {
  cells: Record<string, string | null>;
  /** The cell that shows something wrong: outside the plant's limits, or a failed check. */
  alert: string | null;
};
export type AskTable = {
  title: string;
  /** A "time" is an ISO time, or just a date ("2026-11-23") when only the day is known. */
  columns: { key: string; label: string; kind: "text" | "code" | "time" }[];
  rows: AskRow[];
  total: number;
  /** The whole list can be downloaded. */
  file?: boolean;
};
export type AskAnswer = AskPlant & {
  status: "answered" | "not_found" | "no_records";
  question: AskQuestion;
  /** The number as the plant writes it. */
  value: string;
  /** The answer in words, written by the backend. */
  lead: string;
  rest: string | null;
  pieces: number;
  note: string | null;
  group: { title: string; rows: { label: string; pieces: number; detail: string; meaning: "customer" | "scrapped" | "stock" | null; /** The plant's own name: a place or a defect. */ value: string | null }[] } | null;
  tables: AskTable[];
  next: AskNext[];
};

/** The backend's error body (backend/app/core/errors.py). */
export type ApiErrorBody = { error?: { code?: string; message?: string; request_id?: string; [extra: string]: unknown } };

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
    /** The whole error object, with any extra fields (e.g. import_id on duplicate_file). */
    readonly body?: Record<string, unknown>,
  ) {
    super(message);
  }
}

// ---- Imports (backend/app/modules/ingestion/schemas.py) -------------------------------------

export type ImportStatus = "needs_match" | "needs_answer" | "has_errors" | "ready" | "loaded" | "rolled_back" | "discarded";

export type ImportSheet = { name: string; label: string; rows: number; tables: string[]; header_row: number };

export type ImportSummary = {
  rows_checked: number;
  ready: number;
  warnings: number;
  errors: number;
  by_sheet: Record<string, { rows: number; errors: number; warnings: number }>;
};

export type ImportIssue = {
  level: "error" | "warning" | "info";
  code: string;
  message: string;
  sheet: string | null;
  row: number | null;
  column: string | null;
  value: string | number | boolean | null;
};

/** The file doesn't say how it writes its dates or numbers; `value` is the first such cell. */
export type ImportQuestion = {
  key: "date_order" | "decimal";
  count: number;
  sheet: string;
  row: number;
  column: string;
  value: string;
  options: { value: string; reads_as: string }[];
};

export type ImportJob = {
  id: string;
  number: string;
  status: ImportStatus;
  plant_id: string;
  plant_code: string;
  file_name: string;
  file_size: number;
  template: string;
  sheets: ImportSheet[];
  summary: ImportSummary;
  loaded_counts: Record<string, number> | null;
  created_by: string;
  created_at: string;
  loaded_at: string | null;
  rolled_back_at: string | null;
  questions: ImportQuestion[];
  read_as: Record<string, string>;
  time_zone: string;
};

/** What a column of a plant's own file can hold (backend ingestion/layouts.py). */
export type ColumnField =
  | "serial" | "part_no" | "location" | "time" | "clock" | "machine" | "line" | "operator" | "tool"
  | "lot" | "supplier" | "result" | "defect" | "measurement" | "check_point" | "remarks" | "ignore"
  | "made_lot" | "qty" | "time_start" | "station" | "qty_checked" | "qty_failed" | "tool_out" | "tool_in";

export type MatchColumn = {
  key: string;
  header: string;
  samples: string[];
  distinct: number;
  clock: boolean;
  field: ColumnField | null;
  name: string | null;
  unit: string | null;
  asked: boolean;
};
export type MatchSheet = { name: string; rows: number; skip: boolean; columns: MatchColumn[] };
export type PreviewRow = { kind: "first" | "failed"; row: number; facts: { label: string; value: string | null; at: string | null }[] };

/** Set when the file isn't our own template. `confirmed`: a file of this layout was loaded before. */
export type ImportMatch = {
  layout_id: string | null;
  layout_name: string | null;
  confirmed: boolean;
  answered: boolean;
  sheets: MatchSheet[];
  preview: { sheet: string; rows: PreviewRow[] }[];
  /** Single parts. Lots and tool changes are counted apart. */
  parts: number;
  lots: number;
  pieces: number;
  changes: number;
};

export type ImportDetail = ImportJob & { issues: ImportIssue[]; issues_shown: number; match: ImportMatch | null };

export type ImportList = { items: ImportJob[]; limit: number };

export type PlantHealth = {
  plant_id: string;
  plant_code: string;
  plant_name: string;
  /** Pieces, when the plant tracks lots (`lots` above 0). */
  parts: number;
  lots: number;
  first_at: string | null;
  last_at: string | null;
  stations: string[];
  rows: Record<string, number>;
  last_import: ImportJob | null;
  time_zone: string;
};

export type DataHealth = { plants: PlantHealth[] };

// ---- Trace + containment (backend/app/modules/ncr/schemas.py) -------------------------------

/** POST /ncrs/defect-rejects: parts the plant's own inspections rejected for the defect, from
 *  one import (the newest unless import_id is given); `rejects` is the first 500, oldest first. */
/** POST /ncrs/read-complaint: fields copied from a pasted complaint ("" when not found). */
export type ComplaintRead = {
  customer: string;
  complaint_ref: string;
  part_no: string;
  defect_code: string;
  description: string;
  serials: string[];
  model: string;
};

export type DefectRejects = {
  import_id: string | null;
  defect_code: string;
  total: number;
  rejects: { serial_no: string; line: string; station: string; at: string; raw_value: string | null }[];
};

export type SerialCheck = {
  found: string[];
  unknown: string[];
  lines: string[];
  part_nos: string[];
  first_at: string | null;
  last_at: string | null;
  /** What the plant data knows these numbers as. */
  unit_kind?: UnitKind;
};

export type ToolChangeInfo = {
  station: string;
  at: string;
  tool_out: string | null;
  tool_in: string | null;
  operator_id: string | null;
  source_row: number;
};

export type Candidate = {
  id: string;
  kind: "tool" | "lot" | "manual";
  key: string;
  value: string;
  label: string;
  reason: string;
  parts: number;
  from_ts: string;
  to_ts: string;
  /** Lots: when the first one began (from_ts is when it ended). */
  made_from?: string | null;
  first_serial: string;
  last_serial: string;
  started_by: ToolChangeInfo | null;
  open_end: boolean;
  /** Affected parts this run doesn't hold. Choosing it then needs a reason. */
  missing?: string[];
};

export type OutOfLimit = { station: string; parameter: string; unit: string | null; side: "above" | "below"; lim: number; parts: number };

export type SuspectRange = {
  by_hand?: false;
  candidate: Candidate;
  line: string;
  returned: number;
  parts: number;
  out_of_limit: number;
  caught_in_house: number;
  limits: OutOfLimit[];
  locations: Record<string, number>;
  /** What a location name means when it isn't stock. Missing on ranges frozen before ADR-015. */
  places?: Record<string, "customer" | "scrapped">;
  /** False: no limits cover these parts, so 0 outside says nothing. */
  limits_set?: boolean;
  unit_kind?: UnitKind;
  units?: { number: string; location: string; pieces: number }[];
  /** Why a run that misses some affected parts was still chosen. */
  why_not_all?: string;
};

export type UnitKind = "serial" | "lot";
export type ListedPlace = "stock" | "customer" | "scrapped";

/** What a person listed and blocked when there is no plant data (ADR-014). */
export type ListedParts = {
  by_hand: true;
  unit_kind: UnitKind;
  units: { number: string; pieces: number; place: ListedPlace }[];
  candidate: { label: string; reason: string };
  returned: number;
  parts: number;
  locations: Record<string, number>;
};

export type ChangeKind = "tool" | "material" | "person" | "method" | "setting" | "measurement" | "other";
export type TypedChange = {
  id: string;
  kind: ChangeKind;
  started_at: string;
  before: string | null;
  after: string | null;
  equipment_id: string | null;
  reference: string | null;
};

export type Trace = { check: SerialCheck; line: string | null; candidates: Candidate[]; suggested: SuspectRange | null };

export type ContainmentTask = {
  id: string;
  ncr_id: string;
  kind: "sort" | "customer";
  location: string;
  title: string;
  parts: number;
  status: "open" | "done";
  done_by: string | null;
  done_at: string | null;
  note: string | null;
};

export type NcrDetail = Ncr & {
  description: string | null;
  serials: string[];
  /** The numbers are typed: the plant data doesn't hold them. */
  by_hand: boolean;
  unit_kind: UnitKind;
  units: { number: string; pieces: number | null }[];
  changes: TypedChange[];
  /** 8D sections resting on typed facts, and who typed them ("" if not recorded). */
  entered_by: Record<string, string>;
  /** The confirmed range, or the typed list; frozen at confirmation. */
  containment: SuspectRange | ListedParts | null;
  contained_by: string | null;
  tasks: ContainmentTask[];
  findings: Findings | null;
  report: Report | null;
  actions: CapaAction[];
  people: Record<string, string | null>;
  review_note: string | null;
  submitted_at: string | null;
  approved_at: string | null;
  closed_at: string | null;
  ai_available: boolean;
  /** Who can approve this 8D (labels), never the sender. Empty: nobody can. */
  approvers: string[];
  photos: Photo[];
};

// ---- 8D workflow (backend/app/modules/ncr/schemas.py, investigation/causes.py) --------------

export type Evidence = { id: string; table: string; source_row: number; import_job_id: string; summary: string };

export type Factor = {
  id: string;
  key: string;
  /** "person": added by the engineer, with no score and no plant rows. */
  kind: "parameter" | "tool" | "machine" | "lot" | "operator" | "inspector" | "person";
  group: "occurrence" | "escape";
  label: string;
  station: string | null;
  /** null: too few lots to score. */
  score: number | null;
  why: string;
  stats: Record<string, number>;
  evidence: Evidence[];
  decision: "confirmed" | "dismissed" | null;
  note?: string | null;
  /** Who added it, for kind "person". */
  by?: string;
  change?: { at: string; equipment_id: string | null; reference: string | null };
};

/** `status` is absent on causes ranked before 22 Dec 2026: those all count as ruled out. */
export type RuledOut = { key: string; kind: string; label: string; score: number; why: string; status?: "ruled_out" | "not_proven" };

export type Findings = {
  factors: Factor[];
  ruled_out: RuledOut[];
  timeline: { at: string; label: string; station: string; source_row: number }[];
  /** Absent when the causes were typed: nothing was compared. */
  counts?: { parts: number; returned: number; bad: number; good: number; unit?: "part" | "lot"; too_few?: boolean };
  window?: { from_ts: string; to_ts: string };
  computed_at?: string;
};

export type Sentence = { text: string; cites: string[]; part?: "occurrence" | "escape" | "ruled_out" };

/** One step of a 5-Why. `cites` is empty once a person wrote or changed it. */
export type Why = { part: "occurrence" | "escape"; why: string; because: string; cites: string[] };

export type PhotoSection = "D2" | "D3" | "D4" | "D6";
export type Photo = { id: string; section: PhotoSection; caption: string; width: number; height: number };

export type Section = {
  source: "ai" | "ai_edited" | "person" | "code" | "actions";
  text: string;
  accepted: boolean;
  model?: string;
  drafted_at?: string;
  sentences?: Sentence[];
  /** D4: the text without its 5-Why. The API always sends it there. */
  body?: string;
  whys?: Why[];
  gaps?: string[];
  removed?: { text: string; reason: string }[];
  sources?: Record<string, string>;
};

export type Report = Partial<Record<"D1" | "D2" | "D3" | "D4" | "D5" | "D6" | "D7" | "D8", Section>>;

export type CapaAction = {
  id: string;
  ncr_id: string;
  kind: "corrective" | "preventive";
  title: string;
  owner: string;
  owner_email: string | null;
  due_on: string;
  check: string | null;
  status: "open" | "done";
  evidence: string | null;
  done_by: string | null;
  done_at: string | null;
};

/** GET /ncrs/{id}/history, newest first. */
export type HistoryItem = { at: string; who: string | null; action: string; data: Record<string, unknown> };
export type History = { items: HistoryItem[] };

export type FloorTask = {
  task: ContainmentTask;
  time_zone: string;
  ncr_number: string;
  ncr_title: string;
  part_no: string | null;
  first_serial: string | null;
  last_serial: string | null;
  /** The exact lots or serials to sort, when they were listed by hand. */
  numbers: string[];
};

export type FloorTaskList = { items: FloorTask[] };

// ---- SPC drift warnings (backend/app/modules/drift/schemas.py) -------------------------------

export type DriftWarning = {
  id: string;
  plant_id: string;
  line: string | null;
  station: string;
  equipment_id: string | null;
  parameter: string;
  unit: string | null;
  part_no: string | null;
  kind: "jump" | "creep";
  after_change: boolean;
  /** Its level is the normal now, so checking it changes nothing. */
  settled: boolean;
  started_at: string;
  found_at: string;
  last_at: string;
  ended_at: string | null;
  normal: number;
  now: number;
  low: number | null;
  high: number | null;
  /** Measured since it started, and how many of them are outside the limits. */
  parts: number;
  outside: number;
  status: "open" | "checked" | "removed";
  checked_at: string | null;
  checked_by: string | null;
  reason: string | null;
  ncr_id: string | null;
  /** [time, average], oldest first. */
  chart: [string, number][];
};

export type DriftChange = { kind: string; before: string | null; after: string | null; at: string };
export type DriftDetail = DriftWarning & { time_zone: string; changes: DriftChange[] };
export type DriftPlant = { plant_id: string; name: string; time_zone: string; checking: boolean; failed: boolean; newest_at: string | null; watched: number; learning: number };
export type DriftList = { plants: DriftPlant[]; open: DriftWarning[]; checked: DriftWarning[]; emails_on: boolean };
export type DriftPart = { serial_no: string; ts: string; value: number; outside: boolean };
export type DriftParts = { parts: number; outside: number; rows: DriftPart[] };

// ---- Supplier quality (backend/app/modules/supplier_quality/schemas.py) --------------------

export type SupplierRow = {
  supplier: string;
  lots: number;
  /** Pieces built with its lots, each part once. 0: none in the period. */
  parts_built: number;
  ncrs_open: number;
  ncrs_closed: number;
  /** Pieces reported on NCRs a person marked as this supplier's. */
  parts_reported: number;
  /** null when nothing was built with its material. */
  ppm: number | null;
  median_days_to_close: number | null;
};

export type SupplierList = { days: number | null; since: string | null; suppliers: SupplierRow[] };

export type SupplierNcr = {
  id: string;
  number: string;
  title: string;
  status: NcrStatus;
  plant_code: string;
  created_at: string;
  closed_at: string | null;
  parts_reported: number;
};

export type SupplierDetail = { days: number | null; row: SupplierRow; ncrs: SupplierNcr[] };

/** GET /ncrs/{id}/suppliers: a suggestion for the person who decides, never a cause. */
export type SupplierHint = { supplier: string; lots: string[]; parts: number };

/** Process capability (backend capability module, docs/plans/process-capability.md). */
export type CapabilityRow = {
  /** Opaque: names the plant, measurement and tool. */
  id: string;
  plant_id: string;
  plant_code: string;
  line: string;
  station: string;
  equipment_id: string | null;
  parameter: string;
  unit: string | null;
  part_no: string | null;
  /** Null when the station has no recorded tool changes. */
  tool: string | null;
  low: number | null;
  high: number | null;
  parts: number;
  mean: number | null;
  cp: number | null;
  cpk: number | null;
  pp: number | null;
  ppk: number | null;
  level: "good" | "fair" | "poor" | "unknown";
  why: "capable" | "spread" | "off_centre" | "too_few" | "no_limits";
  near: "upper" | "lower" | null;
  says: string;
  first_at: string;
  last_at: string;
};

export type CapabilityList = { weeks: number | null; rows: CapabilityRow[] };

export type CapabilityDetail = {
  weeks: number | null;
  time_zone: string;
  row: CapabilityRow;
  sd_within: number | null;
  sd_overall: number | null;
  care: boolean;
  outside: number;
  bins: { start: number; end: number; parts: number }[];
  trend: { week: string; parts: number; cpk: number | null; ppk: number | null }[];
  change: { at: string; before: string | null; after: string | null; before_cpk: number | null } | null;
};

/** Defect Pareto (backend/app/modules/pareto/schemas.py). */
export type ParetoBar = { code: string | null; name: string | null; parts: number; share: number; running: number; rate: number | null; rising: boolean };
export type ParetoWhere = ["line" | "station" | "part_no", string] | null;
export type ParetoList = {
  weeks: number | null;
  where: ParetoWhere;
  says: string;
  judged: boolean;
  latest_week: string | null;
  bars: ParetoBar[];
  choices: { lines: string[]; stations: string[]; part_nos: string[] };
  first_week: string | null;
  last_week: string | null;
  time_zone: string;
};
export type ParetoWeek = { week: string; parts: number; checked: number; rate: number | null };
export type ParetoPart = { serial_no: string; plant_id: string; plant_code: string; at: string; line: string | null; station: string | null; part_no: string | null; remarks: string | null };
export type ParetoDetail = {
  weeks: number | null;
  where: ParetoWhere;
  judged: boolean;
  latest_week: string | null;
  bar: ParetoBar;
  before_rate: number | null;
  trend: ParetoWeek[];
  stations: { name: string; parts: number }[];
  part_nos: { name: string; parts: number }[];
  total: number;
  parts: ParetoPart[];
  time_zone: string;
};

/** Rlabs Studio (backend/app/modules/studio/schemas.py). */
export type StudioLoaded = { stations: { process_id: string; line: string; code: string; name: string; version: number; steps: number; new: boolean }[] };
export type StudioStationRow = { process_id: string; code: string; name: string; version: number; steps: number; findings: number; not_read: number; versions: number };
export type StudioLine = { plant_id: string; plant_code: string; line: string; stations: StudioStationRow[] };
export type StudioLines = { lines: StudioLine[] };
export type StudioKind = "scan" | "read" | "check" | "screen" | "send" | "machine" | "hold" | "release";
export type StudioStep = { id: string; kind: StudioKind | string; title: string; detail: string; says: string[]; settings: Record<string, string>; reads: string[]; writes: string[]; operator_sees: string | null };
export type StudioLink = { source: string; target: string; when: string };
export type StudioUse = { step_id: string; how: "set" | "add" | "back" | "read" };
export type StudioValue = { name: string; label: string; unit: string; type: string; changed_by: StudioUse[]; used_by: StudioUse[] };
export type StudioFinding = { kind: string; step_id: string; value: string | null; title: string; body: string; steps: string[] };
export type StudioVersion = { id: string; number: number; file_name: string; created_at: string };
export type StudioStation = {
  process_id: string;
  plant_id: string;
  plant_code: string;
  line: string;
  code: string;
  name: string;
  version: StudioVersion;
  versions: StudioVersion[];
  steps: StudioStep[];
  links: StudioLink[];
  values: StudioValue[];
  findings: StudioFinding[];
  not_read: string[];
  past_parts: StudioPastParts | null;
  time_zone: string;
};
export type StudioPastParts = { file_name: string; parts: number; first_at: string; last_at: string; values: string[] };
export type StudioMoment = { serial: string; at: string };
export type StudioSide = { version: StudioVersion; label: string; made: number | null; stopped: StudioMoment | null; holds: StudioMoment[]; hold_count: number };
export type StudioChangedPart = { serial: string; at: string; readings: Record<string, number | string | null>; before: boolean | null; after: boolean | null };
export type StudioChange = {
  kind: string;
  title: string;
  before: string | null;
  after: string | null;
  step_id: string | null;
  side: "before" | "after";
  effect: string | null;
  tone: "stops" | "parts" | "people" | "unknown" | "none";
  parts: StudioChangedPart[];
  parts_total: number;
};
export type StudioCompare = {
  process_id: string;
  plant_code: string;
  line: string;
  code: string;
  name: string;
  time_zone: string;
  before: StudioSide;
  after: StudioSide;
  verdict: "stops" | "different" | "to_check" | "same" | "no_parts";
  title: string;
  why: string | null;
  fix: string[];
  to_check: string[];
  changes: StudioChange[];
  past_parts: StudioPastParts | null;
};
