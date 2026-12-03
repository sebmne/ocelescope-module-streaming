import type { AlgorithmInfo, BufferConfig, Catalog } from "../api/streaming";
import { bufferMemory, formatCount } from "../lib/config";
import { Box, Flex, Text, Tooltip } from "../ui";
import { BufferDot } from "./BufferDot";

type MemoryBarProps = {
  catalog: Catalog;
  algorithm: AlgorithmInfo;
  buffers: Record<string, BufferConfig>;
  colors: Record<string, string>;
};

/**
 * Where the memory goes: one segment per buffer in its colour, with the private buffers of its
 * heuristic as a lighter part of the same segment.
 */
export function MemoryBar({ catalog, algorithm, buffers, colors }: MemoryBarProps) {
  const parts = algorithm.buffers.map((info) => {
    const config = buffers[info.name];
    const capacity = config?.capacity ?? info.default_capacity;
    const heuristic = config?.heuristic?.name ?? "fifo";
    const total = bufferMemory(catalog, capacity, heuristic, config?.heuristic?.params);
    return { info, capacity, extra: total - capacity, total };
  });
  const memory = parts.reduce((sum, part) => sum + part.total, 0);

  return (
    <Flex direction="column" gap="2">
      <Flex justify="between" align="baseline">
        <Text size="2" color="gray">
          Memory
        </Text>
        <Text size="5" weight="medium">
          {formatCount(memory)}
          <Text size="2" color="gray" weight="regular">
            {" "}
            entries
          </Text>
        </Text>
      </Flex>
      <Flex gap="2px" height="12px">
        {parts.map(({ info, capacity, extra, total }) => (
          <Tooltip
            key={info.name}
            content={`${info.label}: ${formatCount(capacity)}${extra ? ` + ${formatCount(extra)} private` : ""}`}
          >
            <Flex style={{ flexGrow: Math.max(total, memory / 200), flexBasis: 0, minWidth: 4 }} gap="1px">
              <Box style={{ flexGrow: capacity, background: colors[info.name], borderRadius: 3 }} />
              {extra > 0 && (
                <Box
                  style={{
                    flexGrow: extra,
                    borderRadius: 3,
                    background: `repeating-linear-gradient(135deg, ${colors[info.name]} 0 2px, transparent 2px 5px)`,
                    opacity: 0.8,
                  }}
                />
              )}
            </Flex>
          </Tooltip>
        ))}
      </Flex>
      <Flex gap="3" wrap="wrap">
        {parts.map(({ info }) => (
          <Flex key={info.name} align="center" gap="1">
            <BufferDot color={colors[info.name]!} />
            <Text size="1" color="gray">
              {info.label}
            </Text>
          </Flex>
        ))}
        {parts.some((part) => part.extra > 0) && (
          <Flex align="center" gap="1">
            <Box
              width="12px"
              height="8px"
              style={{ background: "repeating-linear-gradient(135deg, var(--gray-9) 0 2px, transparent 2px 5px)" }}
            />
            <Text size="1" color="gray">
              private buffers
            </Text>
          </Flex>
        )}
      </Flex>
    </Flex>
  );
}
