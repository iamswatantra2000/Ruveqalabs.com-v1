import { DeviceGate } from "@/components/shell/device-gate";

/** Shared floor tablets: Signal's floor theme (light polarity, AAA text, 48 px targets). */
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <DeviceGate>
      <div data-theme="floor" className="min-h-dvh bg-canvas text-fg-primary type-floor-body">
        {children}
      </div>
    </DeviceGate>
  );
}
