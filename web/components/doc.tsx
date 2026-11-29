import fs from "node:fs";
import path from "node:path";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { REPO } from "@/lib/data";

/** Renderiza un documento del repositorio (copiado en web/content por scripts/sync.py). */
export function Doc({ file, sourcePath, bare = false }: { file: string; sourcePath: string; bare?: boolean }) {
  const md = fs.readFileSync(path.join(process.cwd(), "content", file), "utf-8");
  return (
    <article className={bare ? "prose-h" : "panel prose-h p-6 sm:p-8"}>
      <ReactMarkdown remarkPlugins={[remarkGfm]}
        components={{
          a: ({ href, children }) => {
            const h = href ?? "";
            const abs = /^https?:/.test(h) ? h : h.startsWith("#") ? h : `${REPO}/blob/main/${path.posix.join(path.posix.dirname(sourcePath), h)}`;
            return <a href={abs} target={abs.startsWith("#") ? undefined : "_blank"} rel="noreferrer">{children}</a>;
          },
        }}>{md}</ReactMarkdown>
      <p className="mt-6 text-xs text-faint">Fuente: <a href={`${REPO}/blob/main/${sourcePath}`} target="_blank" rel="noreferrer">{sourcePath}</a></p>
    </article>
  );
}
