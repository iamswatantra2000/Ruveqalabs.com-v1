import { Download } from "lucide-react";

import { type Asked, query } from "./questions";
import { btn } from "@/features/ncr/flow-ui";

/** The answer's whole list as an Excel file, built by the API. A plain link, so the browser
 *  downloads it with the session cookie. */
export function ListLink({ plant, asked }: { plant: string; asked: Asked }) {
  return (
    <a href={`/api/ask/answer/file?${query(plant, asked)}`} download className={`${btn.ghost} self-start`}>
      <Download aria-hidden size={16} strokeWidth={2} />
      Download list
    </a>
  );
}
