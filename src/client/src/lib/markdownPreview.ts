/** Hide complete leading metadata in presentation without changing the document. */
export function markdownPreview(source: string): string {
  return source.replace(/^---\r?\n(?:[^\r\n]*\r?\n)*?---(?:\r?\n|$)/, "");
}
