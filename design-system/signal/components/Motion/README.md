# Motion

Motion explains a change; it never decorates. Three durations, two curves, one reduced-motion rule.

- `duration-fast` (120 ms) hover/press/toggles · `duration-base` (180 ms) popovers, tooltips, toasts · `duration-slow` (240 ms) drawers, dialogs, evidence panel.
- `ease-out` for everything entering or responding; `ease-in` for leaving.
- AI text streams at `duration-stream` (30 ms per word) and the whole block finishes within 1.2 s; long investigations show named steps, never a bare spinner.
- `prefers-reduced-motion: reduce`: no translate or scale; opacity fades at `duration-fast` only; streamed AI text appears whole. `components/bundle.css` enforces this globally.
- Nothing moves on its own except progress indicators while work is running.
- The one brand motion is the logo intro (see the **Logo** card): website first visit and app launch only, once per visit, static logo under reduced motion.
