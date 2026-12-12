import "@/styles/landing.css";

// Runs before the page paints: the Signal logo intro plays on every full page load (first visit
// and refresh), never under reduced motion. The landing page is dark only for now (a light
// version comes later), so no theme script here.
const BEFORE_PAINT = `try{document.documentElement.dataset.intro=matchMedia("(prefers-reduced-motion: reduce)").matches?"skip":"play"}catch(e){document.documentElement.dataset.intro="skip"}`;

/** ruveqalabs.com: the public site. No app shell, no sign-in. */
export default function SiteLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <script dangerouslySetInnerHTML={{ __html: BEFORE_PAINT }} />
      {children}
    </>
  );
}
