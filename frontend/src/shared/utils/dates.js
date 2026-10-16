
// Converts a date-like value to a sortable timestamp.
export function toTimestamp(value) {
  if (!value) return 0;
  const timestamp = new Date(value).getTime();
  return Number.isFinite(timestamp) ? timestamp : 0;
}

// Formats a date-like value with caller-provided display options.
export function formatDate(value, options) {
  if (!value) return "-";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "-";
  return date.toLocaleDateString("en-US", options);
}

// Formats a date using the application's long-date style.
export function formatLongDate(value) {
  return formatDate(value, {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

// Formats a date and time for application metadata.
export function formatDateTime(value, options) {
  if (!value) return "-";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "-";
  return date.toLocaleString("en-US", options);
}

// Converts a date-like value to an ISO calendar date.
export function toIsoDate(value) {
  if (!value) return null;
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return null;
  return date.toISOString();
}
