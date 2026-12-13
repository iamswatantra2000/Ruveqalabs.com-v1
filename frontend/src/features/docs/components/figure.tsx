import Image from "next/image";

/** Docs/Figure: an image from the web (or our own), with a caption and its credit line.
 *  Rules (content/docs/README.md, "Images"): openly licensed or public domain, stored in
 *  public/docs-images/<section>/, listed in content/docs/image-credits.md. Our own screenshots
 *  of the demo plant leave out author, licence and source, and show the caption only. Charts are saved on white so
 *  they read in both themes. Server component. */
export function Figure({
  src,
  alt,
  width,
  height,
  caption,
  author,
  licence,
  licenceUrl,
  source,
}: {
  src: string;
  alt: string;
  /** Strings: next-mdx-remote strips JS expressions such as width={1400} from MDX. */
  width: number | string;
  height: number | string;
  caption: string;
  /** Web images only. Leave out author, licence and source for our own screenshots. */
  author?: string;
  licence?: string;
  licenceUrl?: string;
  /** The file's page on its source site, e.g. its Wikimedia Commons page. */
  source?: string;
}) {
  return (
    <figure className="!mt-8 flex max-w-docs-prose flex-col gap-2">
      <Image
        src={src}
        alt={alt}
        width={Number(width)}
        height={Number(height)}
        sizes="(min-width: 1024px) 672px, 100vw"
        className="h-auto w-full rounded-card border border-subtle"
      />
      <figcaption className="flex flex-col gap-0.5 type-docs-caption text-fg-muted">
        <span className="type-docs-small text-fg-secondary">{caption}</span>
        {author && licence && source && (
          <span>
            Image: {author}
            {", "}
            {licenceUrl ? (
              <a href={licenceUrl} rel="license noopener" target="_blank">
                {licence}
              </a>
            ) : (
              licence
            )}
            {", via "}
            <a href={source} rel="noopener" target="_blank">
              {new URL(source).hostname.replace(/^www\./, "")}
            </a>
          </span>
        )}
      </figcaption>
    </figure>
  );
}
