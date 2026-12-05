import "@/styles/site.css";

// Runs before the page paints, so a returning visitor never sees the intro flash.
// "Once per visit" = once per browser tab session.
const INTRO_GATE = `try{var d=document.documentElement;if(sessionStorage.getItem("rq_intro")||matchMedia("(prefers-reduced-motion: reduce)").matches){d.dataset.intro="skip"}else{d.dataset.intro="play";sessionStorage.setItem("rq_intro","1")}}catch(e){document.documentElement.dataset.intro="skip"}`;

/** ruveqalabs.com: the public site. No app shell, no sign-in. */
export default function SiteLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <script dangerouslySetInnerHTML={{ __html: INTRO_GATE }} />
      {children}
    </>
  );
}
