// Next's asset types (static imports of .svg/.png give a StaticImageData). next-env.d.ts carries
// them too, but it is generated and gitignored, so a fresh checkout (CI) has no copy before the
// first build. Keeping the references here makes `npm run typecheck` work on a clean clone.
/// <reference types="next" />
/// <reference types="next/image-types/global" />
