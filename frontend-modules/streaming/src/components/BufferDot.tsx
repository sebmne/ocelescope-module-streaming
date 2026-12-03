/** The colour of a buffer, as a dot next to its name. */
export function BufferDot({ color, size = 8, hollow }: { color: string; size?: number; hollow?: boolean }) {
  return (
    <span
      aria-hidden
      style={{
        display: "inline-block",
        flexShrink: 0,
        width: size,
        height: size,
        borderRadius: "50%",
        background: hollow ? "transparent" : color,
        border: `1.5px solid ${color}`,
      }}
    />
  );
}
