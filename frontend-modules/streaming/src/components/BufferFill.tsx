import type { BufferStatus, FillSamples } from "../api/streaming";
import { colorOfPath, formatCount } from "../lib/config";
import { Box, Card, Flex, Text, Tooltip } from "../ui";
import { BufferDot } from "./BufferDot";

const WIDTH = 180;
const HEIGHT = 40;
const PAD = 2;

type BufferFillProps = {
  buffers: BufferStatus[];
  fill: FillSamples | null;
  colors: Record<string, string>;
  label: (path: string) => string;
};

/** One small card per buffer (and private buffer): its fill over the replay and its evictions. */
export function BufferFill({ buffers, fill, colors, label }: BufferFillProps) {
  return (
    <Flex gap="2" wrap="wrap">
      {buffers.map((buffer) => (
        <FillCard
          key={buffer.path}
          buffer={buffer}
          color={colorOfPath(colors, buffer.path)}
          label={label(buffer.path)}
          positions={fill?.positions}
          sizes={fill?.sizes[buffer.path]}
        />
      ))}
    </Flex>
  );
}

type FillCardProps = {
  buffer: BufferStatus;
  color: string;
  label: string;
  positions?: number[];
  sizes?: number[];
};

function FillCard({ buffer, color, label, positions, sizes }: FillCardProps) {
  const isPrivate = buffer.path.includes("/");
  const premature = buffer.evictions ? buffer.premature / buffer.evictions : null;
  return (
    <Card size="1" style={{ width: WIDTH + 26, borderStyle: isPrivate ? "dashed" : undefined }}>
      <Flex justify="between" align="center" gap="1">
        <Flex align="center" gap="1" minWidth="0">
          <BufferDot color={color} hollow={isPrivate} />
          <Text size="1" weight="medium" truncate title={buffer.path}>
            {label}
          </Text>
        </Flex>
        <Text size="1" color="gray" style={{ flexShrink: 0 }}>
          {formatCount(buffer.size)}
          {buffer.capacity !== null && ` / ${formatCount(buffer.capacity)}`}
        </Text>
      </Flex>
      {positions && sizes ? (
        <Sparkline positions={positions} sizes={sizes} capacity={buffer.capacity} color={color} />
      ) : (
        <Box height={`${HEIGHT}px`} />
      )}
      <Tooltip
        content={`${formatCount(buffer.premature)} of ${formatCount(buffer.evictions)} evictions were premature: the key came back later.`}
      >
        <Text size="1" color="gray">
          {buffer.heuristic} · {formatCount(buffer.evictions)} evicted
          {premature !== null && ` · ${(premature * 100).toFixed(0)}% early`}
        </Text>
      </Tooltip>
    </Card>
  );
}

type SparklineProps = { positions: number[]; sizes: number[]; capacity: number | null; color: string };

function Sparkline({ positions, sizes, capacity, color }: SparklineProps) {
  const peak = Math.max(1, ...sizes, capacity ?? 0) * 1.05;
  const first = positions[0] ?? 0;
  const span = Math.max(1, (positions[positions.length - 1] ?? 1) - first);
  const x = (position: number) => PAD + ((position - first) / span) * (WIDTH - 2 * PAD);
  const y = (size: number) => HEIGHT - PAD - (size / peak) * (HEIGHT - 2 * PAD);
  const points = positions.map((position, i) => `${x(position)},${y(sizes[i] ?? 0)}`).join(" ");
  return (
    <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} width={WIDTH} height={HEIGHT} style={{ display: "block" }} aria-hidden>
      <line x1={PAD} x2={WIDTH - PAD} y1={HEIGHT - PAD} y2={HEIGHT - PAD} stroke="var(--gray-a6)" />
      {capacity !== null && (
        <line x1={PAD} x2={WIDTH - PAD} y1={y(capacity)} y2={y(capacity)} stroke="var(--gray-8)" strokeDasharray="4 3" />
      )}
      <polyline points={points} fill="none" stroke={color} strokeWidth={2} strokeLinejoin="round" />
    </svg>
  );
}
