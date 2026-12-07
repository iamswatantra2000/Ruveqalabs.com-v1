import { notFound } from "next/navigation";

/** Any other /docs/* URL (wrong depth, unknown section) renders the docs 404 inside the shell
 *  instead of the app-wide one. */
export default function DocsCatchAll() {
  notFound();
}
