import "@/styles/site.css";

// Runs before the page paints:
// - the site is light unless the visitor chose a theme (Signal: light for marketing pages);
// - the logo intro plays once per tab session, never under reduced motion.
const BEFORE_PAINT = `try{var d=document.documentElement;if(!/(?:^|; )rq_theme=/.test(document.cookie))d.dataset.theme="light";if(sessionStorage.getItem("rq_intro")||matchMedia("(prefers-reduced-motion: reduce)").matches){d.dataset.intro="skip"}else{d.dataset.intro="play";sessionStorage.setItem("rq_intro","1")}}catch(e){document.documentElement.dataset.intro="skip"}`;

/** ruveqalabs.com: the public site. No app shell, no sign-in. */
export default function SiteLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <script dangerouslySetInnerHTML={{ __html: BEFORE_PAINT }} />
      {children}
    </>
  );
}
