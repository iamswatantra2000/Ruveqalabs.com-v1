import type { ReactNode } from "react";

/** The diagram as a plain list: the no-JS rendering and the fallback for unknown names. */
export function PartList({ parts }: { parts: { id: string; title: string; body: ReactNode }[] }) {
  return (
    <ol className="flex list-none flex-col gap-4 pl-0 [&>li]:mt-0">
      {parts.map((p) => (
        <li key={p.id} className="flex flex-col gap-1">
          <p className="!m-0 type-docs-h4 text-fg-primary">{p.title}</p>
          <div className="type-docs-small text-fg-secondary [&>*+*]:mt-2">{p.body}</div>
        </li>
      ))}
    </ol>
  );
}
