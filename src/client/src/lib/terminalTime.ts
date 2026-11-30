/** Match terminal titles while preserving the browser's local time zone. */
export function formatTerminalTime(value?: string | null, now = new Date()): string {
  if (!value) return "-";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  const pad = (n: number) => String(n).padStart(2, "0");
  const text = `${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(date.getMinutes())}`;
  return date.getFullYear() === now.getFullYear() ? text : `${date.getFullYear()}-${text}`;
}
