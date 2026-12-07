import type { ReactNode } from "react";

import { Callout } from "./callout";
import { Diagram, Part } from "./diagram/diagram";
import { Feedback } from "./feedback";
import { Keycap } from "./keycap";
import { LessonCard } from "./lesson-card";
import { Next } from "./next-card";
import { Playground } from "./playground/playground";
import { ProgressBar } from "./progress-bar";
import { Option, Question, Quiz } from "./quiz/quiz";
import { Role, RoleTabs } from "./role-tabs";
import { SectionCard } from "./section-card";
import { StatusPill } from "./status-pill";
import { Step, Steps } from "./steps";
import { Term } from "./term";
import { TryIt } from "./try-it";

/** Dev-only gallery of every docs component with sample content, for checking against the
 *  Figma Components page (61:370) and Diagrams & Playgrounds (62:2). Rohan mounts it at
 *  /docs/dev/components in dev only (build-plan Requests R3). Server component; wrap in
 *  `.docs-prose` like a page so prose styles apply. */
function Specimen({ name, node, children }: { name: string; node: string; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-4 border-t border-subtle pt-8" aria-labelledby={`g-${name}`}>
      <h2 id={`g-${name}`} className="!m-0 flex items-baseline gap-3 type-docs-h3 text-fg-primary">
        {name}
        <span className="type-docs-code text-fg-muted">{node}</span>
      </h2>
      {children}
    </section>
  );
}

const DIAGRAMS: [string, [string, string][]][] = [
  ["8d-steps", [["d0", "D0 · Plan"], ["d1", "D1 · Establish a team"], ["d2", "D2 · Define the problem"], ["d3", "D3 · Contain"], ["d4", "D4 · Root cause"], ["d5", "D5 · Choose fixes"], ["d6", "D6 · Implement"], ["d7", "D7 · Prevent"], ["d8", "D8 · Congratulate"]]],
  ["ncr-lifecycle", [["draft", "Draft"], ["investigating", "Investigating"], ["contained", "Contained"], ["review", "8D in review"], ["actions", "Actions open"], ["verifying", "Verifying"], ["closed", "Closed"]]],
  ["fishbone", [["people", "People"], ["machine", "Machine"], ["material", "Material"], ["method", "Method"], ["measurement", "Measurement"], ["environment", "Environment"], ["head", "Head · The problem"]]],
  ["genealogy-trace", [["backward", "Backward: from a part to its history"], ["forward", "Forward: from a cause to every part it touched"]]],
  ["isa95-levels", [["l4", "Level 4 · Business (ERP)"], ["l3", "Level 3 · MES"], ["l2", "Level 2 · Monitoring and control"], ["l1", "Level 1 · Sensing"], ["l0", "Level 0 · The physical process"]]],
];

export function ComponentGallery() {
  return (
    <div className="docs-prose flex flex-col gap-12">
      <Specimen name="Callout" node="73:900">
        {(["note", "tip", "warning", "ai", "todo"] as const).map((t) => (
          <Callout key={t} type={t}>
            <p>Sample {t} callout. Press force on ST20 rose after the die change at 21:55.</p>
          </Callout>
        ))}
      </Specimen>
      <Specimen name="Term" node="73:950">
        <p>
          Write the problem as <Term id="5w2h">5W2H</Term> before you look for a cause.
        </p>
      </Specimen>
      <Specimen name="Quiz" node="73:960">
        <Quiz id="gallery-quiz">
          <Question prompt="Which point starts the suspect range?" why="The first part made after the problem began.">
            <Option correct>The first part pressed after the die change</Option>
            <Option>The first part the customer rejected</Option>
            <Option>The first part of the shift</Option>
          </Question>
          <Question prompt="What does Why answer in 5W2H?" why="The impact, not the cause.">
            <Option>The root cause</Option>
            <Option correct>Why it is a problem</Option>
          </Question>
        </Quiz>
      </Specimen>
      <Specimen name="Steps" node="73:999">
        <Steps id="gallery-steps">
          <Step title="Open the demo plant">
            <p>Choose Demo Brackets (fake), Plant 1 · Line 3.</p>
          </Step>
          <Step title="Open NCR-MNS-2026-014">
            <p>It is the cracked-bracket complaint.</p>
          </Step>
          <Step title="Run the genealogy trace">
            <p>Set the start point at the die change.</p>
          </Step>
        </Steps>
      </Specimen>
      <Specimen name="TryIt" node="73:1010">
        <TryIt href="/demo/ncrs/NCR-MNS-2026-014/containment">See containment in the demo plant</TryIt>
      </Specimen>
      <Specimen name="RoleTabs" node="73:1020">
        <RoleTabs>
          <Role name="Quality engineer">
            <p>You run the trace and draft D2.</p>
          </Role>
          <Role name="Quality head">
            <p>You review the 8D before it goes to the customer.</p>
          </Role>
          <Role name="Admin">
            <p>You connect the MES exports.</p>
          </Role>
        </RoleTabs>
      </Specimen>
      {DIAGRAMS.map(([name, parts]) => (
        <Specimen key={name} name={`Diagram · ${name}`} node="62:2">
          <Diagram name={name}>
            {parts.map(([id, title]) => (
              <Part key={id} id={id} title={title}>
                <p>Sample text for {title}.</p>
              </Part>
            ))}
          </Diagram>
        </Specimen>
      ))}
      {["suspect-range", "problem-statement", "five-why", "oee", "cpk", "control-chart-rules", "unknown-name"].map((name) => (
        <Specimen key={name} name={`Playground · ${name}`} node="62:2">
          <Playground name={name} />
        </Specimen>
      ))}
      <Specimen name="Next" node="75:600">
        <Next href="/docs/learn/describe-a-problem">Describing a problem with 5W2H and is / is not</Next>
        <Next href="/docs/learn/not-written-yet">A lesson that isn&apos;t written yet</Next>
      </Specimen>
      <Specimen name="Feedback" node="75:580">
        <Feedback href="/docs/dev/components" />
      </Specimen>
      <Specimen name="Status pill · Progress bar · Keycap" node="68:235 · 68:260">
        <div className="flex flex-wrap items-center gap-3">
          {(["not-started", "in-progress", "done", "draft", "coming-soon", "planned"] as const).map((s) => (
            <StatusPill key={s} status={s} />
          ))}
        </div>
        <ProgressBar value={40} label="Sample progress" />
        <ProgressBar value={100} tone="success" label="Sample complete" />
        <p>
          Move with <Keycap>←</Keycap> <Keycap>→</Keycap>
        </p>
      </Specimen>
      <Specimen name="Lesson card · Section card" node="76:700 · 76:720">
        <div className="grid gap-4 sm:grid-cols-2">
          <LessonCard eyebrow="Lesson 4" status="in-progress" title="The 8D method, D0 to D8" blurb="The eight disciplines and what done looks like." time="12 min" quiz="Quiz · 4 questions" progress={40} href="/docs/learn/8d-method" />
          <LessonCard eyebrow="Lesson 1" status="coming-soon" title="What quality means on a production line" blurb="Defects, specifications and the cost of a part that escapes." />
          <SectionCard eyebrow="Start here" status="done" title="Get started" blurb="What Ruveqalabs is and your first 8D." progress={100} href="/docs/get-started/quick-start" />
          <SectionCard eyebrow="Planned" status="planned" title="SPC drift early warning" blurb="Planned feature." />
        </div>
      </Specimen>
    </div>
  );
}
