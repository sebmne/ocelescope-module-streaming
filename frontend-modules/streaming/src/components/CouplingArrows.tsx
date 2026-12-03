import { type ReactNode, useLayoutEffect, useRef, useState } from "react";
import type { CouplingInfo } from "../api/streaming";

/** The space around the buffers in which the arrows run. */
export const GUTTER = 48;

const COLOR = "var(--mantine-color-orange-6)";
/** The distance between parallel arrows. */
const LANE = 14;

type Box = { left: number; right: number; top: number; bottom: number };
type Point = [x: number, y: number];

/** Whether the parameters of the algorithm enable a coupling. */
export function isEnabled(coupling: CouplingInfo, params: Record<string, unknown>): boolean {
  return coupling.param === null || coupling.values.includes(params[coupling.param] as boolean | string);
}

/** Merges each pair of opposite couplings with the same label into one arrow with two heads. */
function toArrows(couplings: CouplingInfo[]) {
  const arrows: { coupling: CouplingInfo; mutual: boolean }[] = [];
  for (const coupling of couplings) {
    const opposite = arrows.find(
      ({ coupling: other }) =>
        other.source === coupling.target && other.target === coupling.source && other.label === coupling.label,
    );
    if (opposite) opposite.mutual = true;
    else arrows.push({ coupling, mutual: false });
  }
  return arrows;
}

/**
 * Draws couplings between buffers as dashed arrows on top of its children. The buffers are the
 * descendants with a `data-buffer` attribute, arranged in rows with gaps of size GUTTER.
 */
export function CouplingArrows({ couplings, children }: { couplings: CouplingInfo[]; children: ReactNode }) {
  const ref = useRef<HTMLDivElement>(null);
  const [boxes, setBoxes] = useState<Record<string, Box>>({});

  // Measured again whenever the buffers change or wrap differently.
  useLayoutEffect(() => {
    const container = ref.current;
    if (!container) return;
    const measure = () => setBoxes(measureBuffers(container));
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(container);
    return () => observer.disconnect();
  }, [children]);

  return (
    <div ref={ref} style={{ position: "relative", width: "100%" }}>
      {children}
      <svg
        width="100%"
        height="100%"
        style={{ position: "absolute", inset: 0, overflow: "visible", pointerEvents: "none" }}
        aria-hidden
      >
        {toArrows(couplings).map(({ coupling, mutual }, index) => {
          const source = boxes[coupling.source];
          const target = boxes[coupling.target];
          if (!source || !target) return null;
          const key = `${coupling.source}-${coupling.target}-${coupling.label}`;
          const points = route(source, target, boxes, index);
          return <CouplingArrow key={key} points={points} label={coupling.label} mutual={mutual} />;
        })}
      </svg>
    </div>
  );
}

/** The positions of the buffers relative to the container. */
function measureBuffers(container: HTMLElement): Record<string, Box> {
  const origin = container.getBoundingClientRect();
  const boxes: Record<string, Box> = {};
  for (const element of container.querySelectorAll<HTMLElement>("[data-buffer]")) {
    const { left, right, top, bottom } = element.getBoundingClientRect();
    boxes[element.dataset.buffer as string] = {
      left: left - origin.left,
      right: right - origin.left,
      top: top - origin.top,
      bottom: bottom - origin.top,
    };
  }
  return boxes;
}

/**
 * An orthogonal path from source to target through the gaps between the rows, so that it crosses
 * no buffer. Within a row or to the next row it uses the gap between them; otherwise it runs along
 * the left side of all buffers. Each arrow has its own lane.
 */
function route(source: Box, target: Box, boxes: Record<string, Box>, index: number): Point[] {
  const shift = (index % 3) * LANE;
  const from = (source.left + source.right) / 2 - 2 * LANE + shift;
  const to = (target.left + target.right) / 2 + 2 * LANE - shift;
  const lane = GUTTER / 2 - LANE + shift;

  if (target.top === source.top) {
    const y = rowBottom(source, boxes) + lane;
    return [
      [from, source.bottom],
      [from, y],
      [to, y],
      [to, target.bottom],
    ];
  }
  const down = target.top > source.top;
  const start = down ? source.bottom : source.top;
  const end = down ? target.top : target.bottom;
  const leave = down ? rowBottom(source, boxes) + lane : source.top - lane;
  const arrive = down ? target.top - GUTTER + lane : rowBottom(target, boxes) + GUTTER - lane;
  const isAdjacent = Math.abs(arrive - leave) <= GUTTER;
  if (isAdjacent) {
    return [
      [from, start],
      [from, leave],
      [to, leave],
      [to, end],
    ];
  }
  const side = Math.min(...Object.values(boxes).map((box) => box.left)) - lane;
  return [
    [from, start],
    [from, leave],
    [side, leave],
    [side, arrive],
    [to, arrive],
    [to, end],
  ];
}

/** The bottom of the tallest buffer in the row of `box`. */
function rowBottom(box: Box, boxes: Record<string, Box>): number {
  const row = Object.values(boxes).filter((other) => other.top === box.top);
  return Math.max(...row.map((other) => other.bottom));
}

function CouplingArrow({ points, label, mutual }: { points: Point[]; label: string; mutual: boolean }) {
  // The label is placed on the last horizontal segment, where the arrow approaches its target.
  const [left, right] = points.slice(-3, -1) as [Point, Point];
  return (
    <g fill="none" stroke={COLOR} strokeWidth="1.5">
      <polyline points={points.map((point) => point.join(",")).join(" ")} strokeDasharray="5 4" />
      <path d={arrowHead(points[points.length - 1] as Point, points[points.length - 2] as Point)} />
      {mutual && <path d={arrowHead(points[0] as Point, points[1] as Point)} />}
      <text
        x={(left[0] + right[0]) / 2}
        y={left[1] + 3}
        textAnchor="middle"
        fontSize="10"
        fill={COLOR}
        stroke="var(--mantine-color-body)"
        strokeWidth="5"
        paintOrder="stroke"
      >
        on eviction: {label}
      </text>
    </g>
  );
}

/** The head of an arrow that ends at `tip` with a vertical segment from `before`. */
function arrowHead([x, y]: Point, [, before]: Point): string {
  const back = before < y ? y - 6 : y + 6;
  return `M${x - 4} ${back} L${x} ${y} L${x + 4} ${back}`;
}
