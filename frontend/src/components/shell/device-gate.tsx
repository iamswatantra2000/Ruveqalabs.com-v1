import { Monitor } from "lucide-react";

/** The app is for plant desktops and tablets only: phones are not allowed on the floor. Below
 *  768 px the children hide and this notice shows (CSS only, so it is right on first paint;
 *  styles/portal.css › Device gate). Wrap every signed-in or sign-in layout in it. */
export function DeviceGate({ children }: { children: React.ReactNode }) {
  return (
    <>
      <div className="device-only">{children}</div>
      <div role="note" className="device-notice min-h-dvh flex-col items-center justify-center gap-4 bg-canvas px-8 text-center">
        <span className="flex size-14 items-center justify-center rounded-full bg-sunken text-fg-secondary">
          <Monitor aria-hidden size={26} strokeWidth={1.5} />
        </span>
        <h1 className="type-title-2 text-fg-primary">Open Ruveqalabs on a desktop or tablet</h1>
        <p className="max-w-xs type-body-sm text-fg-secondary">
          Phones aren&apos;t used on the plant floor, so Ruveqalabs works on plant desktops and tablets only.
        </p>
      </div>
    </>
  );
}
