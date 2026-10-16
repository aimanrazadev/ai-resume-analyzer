
// Renders a compact skill label with an optional semantic tone.
export default function SkillPill({ children, tone = "neutral" }) {
  const toneClass = {
    positive: "ds-tone-positive",
    negative: "ds-tone-negative",
    warning: "ds-tone-warning",
    primary: "ds-tone-primary",
    neutral: "ds-tone-neutral",
  }[tone] || "ds-tone-neutral";

  return <span className={`ds-skill-pill ${toneClass}`}>{children}</span>;
}
