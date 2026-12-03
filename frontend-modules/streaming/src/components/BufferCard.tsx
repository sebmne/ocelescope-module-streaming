import { CornerDownRightIcon, EyeIcon, Link2Icon } from "lucide-react";
import type { BufferConfig, BufferInfo, Catalog, CouplingInfo } from "../api/streaming";
import {
  bufferMemory,
  CAPACITY_STEPS,
  canServe,
  capacityMax,
  findHeuristic,
  formatCount,
  fromSlider,
  heuristicConfig,
  heuristicParams,
  toSlider,
} from "../lib/config";
import { Badge, Card, Code, Flex, Slider, Text, TextField, Tooltip } from "../ui";
import { BufferDot } from "./BufferDot";
import { HeuristicChips } from "./HeuristicChips";
import { ParamsFields } from "./ParamsFields";

type BufferCardProps = {
  catalog: Catalog;
  info: BufferInfo;
  config: BufferConfig;
  color: string;
  /** The enabled couplings this buffer takes part in, with the other buffer. */
  couplings: { coupling: CouplingInfo; other: BufferInfo; otherColor: string }[];
  onChange: (config: BufferConfig) => void;
};

/** One buffer: its capacity on a slider, its heuristic, and what the heuristic adds. */
export function BufferCard({ catalog, info, config, color, couplings, onChange }: BufferCardProps) {
  const name = config.heuristic?.name ?? "fifo";
  const heuristic = findHeuristic(catalog, name);
  const params = heuristicParams(heuristic, config.heuristic?.params);
  const memory = bufferMemory(catalog, config.capacity, name, params);
  const max = capacityMax(info, config.capacity);
  const setCapacity = (capacity: number) => onChange({ ...config, capacity: Math.max(1, Math.round(capacity) || 1) });

  return (
    <Card size="2" style={{ borderLeft: `4px solid ${color}` }}>
      <Flex direction="column" gap="3">
        <Flex justify="between" align="center" gap="2">
          <Tooltip
            content={
              <>
                {info.description}
                <br />
                {info.key} → {info.value}
              </>
            }
          >
            <Flex align="center" gap="2" minWidth="0">
              <BufferDot color={color} size={10} />
              <Text size="3" weight="bold" truncate>
                {info.label}
              </Text>
            </Flex>
          </Tooltip>
          <Flex gap="1" align="center" flexShrink="0">
            {info.holds_model && (
              <Tooltip content="The model is read from this buffer">
                <Badge color="blue" variant="soft">
                  <EyeIcon size={12} aria-label="read by emit" />
                </Badge>
              </Tooltip>
            )}
            {couplings.map(({ coupling, other, otherColor }) => (
              <Tooltip key={`${coupling.source}-${coupling.target}`} content={coupling.label}>
                <Badge color="orange" variant="soft">
                  <Link2Icon size={12} aria-hidden />
                  <BufferDot color={otherColor} size={6} />
                  {other.label}
                </Badge>
              </Tooltip>
            ))}
          </Flex>
        </Flex>

        <Flex align="center" gap="3">
          <Slider
            size="1"
            min={0}
            max={CAPACITY_STEPS}
            value={[toSlider(config.capacity, max)]}
            onValueChange={([position]) => position !== undefined && setCapacity(fromSlider(position, max))}
            aria-label={`Capacity of ${info.label}`}
            style={{ flexGrow: 1 }}
          />
          <TextField.Root
            size="1"
            type="number"
            min={1}
            aria-label={`Capacity of ${info.label}`}
            value={String(config.capacity)}
            onChange={(event) => setCapacity(Number(event.target.value))}
            style={{ width: 84 }}
          />
        </Flex>

        <HeuristicChips
          heuristics={catalog.heuristics}
          value={name}
          isAllowed={(candidate) => canServe(candidate, info)}
          onChange={(next) => onChange({ ...config, heuristic: heuristicConfig(catalog, next) })}
        />

        {heuristic && (Object.keys((heuristic.params_schema.properties ?? {}) as object).length > 0 ||
          heuristic.private_buffers.length > 0) && (
          <Flex direction="column" gap="2" pl="3" style={{ borderLeft: "1px dashed var(--gray-a6)" }}>
            <ParamsFields
              schema={heuristic.params_schema}
              values={params}
              onChange={(values) => onChange({ ...config, heuristic: { name, params: values } })}
            />
            {heuristic.private_buffers.map((privateBuffer) => {
              const capacity =
                privateBuffer.capacity === "c" ? config.capacity : Number(params[privateBuffer.capacity] ?? 0);
              const nested = privateBuffer.heuristic ? findHeuristic(catalog, privateBuffer.heuristic) : undefined;
              return (
                <Tooltip key={privateBuffer.name} content={privateBuffer.description}>
                  <Flex align="center" gap="2">
                    <CornerDownRightIcon size={12} color="var(--gray-9)" aria-hidden />
                    <BufferDot color={color} size={8} hollow />
                    <Code size="1" variant="ghost">
                      {privateBuffer.name}
                    </Code>
                    <Text size="1" color="gray">
                      {formatCount(capacity)}
                      {nested && ` · ${nested.label}`}
                    </Text>
                  </Flex>
                </Tooltip>
              );
            })}
          </Flex>
        )}

        <Text size="1" color="gray" align="right">
          {formatCount(memory)} entries
        </Text>
      </Flex>
    </Card>
  );
}
