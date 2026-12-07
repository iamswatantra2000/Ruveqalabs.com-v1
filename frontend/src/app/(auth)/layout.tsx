import { Logo } from "@/components/shell/logo";

/** Sign-in screens: logo on top, one centred card, the audit promise underneath. */
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-dvh flex-col items-center bg-canvas px-4 pt-[12vh] pb-12">
      <Logo />
      <main id="main" className="mt-8 w-full max-w-[400px] rounded-card border border-subtle bg-surface p-6 shadow-overlay">
        {children}
      </main>
      <p className="mt-6 max-w-[400px] text-center type-caption text-fg-muted">
        Every sign-in is recorded in the audit trail.
      </p>
    </div>
  );
}
