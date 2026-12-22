import "@/styles/landing.css";

// Runs before the page paints: the Signal logo intro plays once per browser tab session on the
// home page (calm pass, 21 Dec 2026: refreshes and return visits go straight to the page), never
// on other pages and never under reduced motion. The landing page is dark only for now (a light
// version comes later), so no theme script here.
const BEFORE_PAINT = `try{var v=location.pathname!=="/"||sessionStorage.getItem("rq-intro")||matchMedia("(prefers-reduced-motion: reduce)").matches?"skip":"play";document.documentElement.dataset.intro=v;if(v==="play")sessionStorage.setItem("rq-intro","1")}catch(e){document.documentElement.dataset.intro="skip"}`;

/** ruveqalabs.com: the public site. No app shell, no sign-in. */
export default function SiteLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <script dangerouslySetInnerHTML={{ __html: BEFORE_PAINT }} />
      {children}
    </>
  );
}
