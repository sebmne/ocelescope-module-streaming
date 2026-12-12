import { LayoutGridIcon, NetworkIcon } from "lucide-react";
import { useState } from "react";
import type { AlgorithmInfo, Catalog } from "../api/streaming";
import { BufferCard } from "../components/BufferCard";
import { isEnabled } from "../components/CouplingArrows";
import { HeuristicChips } from "../components/HeuristicChips";
import { MemoryBar } from "../components/MemoryBar";
import { TopologyEditor } from "../components/TopologyEditor";
import { bufferColors, type Draft, sharedHeuristic, withHeuristicEverywhere } from "../lib/config";
import { Card, Field, Flex, Grid, SegmentedControl } from "../ui";

type BuffersStepProps = {
  catalog: Catalog;
  algorithm: AlgorithmInfo;
  draft: Draft;
  onChange: (draft: Draft) => void;
};

/** The capacity and heuristic of every buffer, and the memory they take together. */
export default function BuffersStep({ catalog, algorithm, draft, onChange }: BuffersStepProps) {
  const [view, setView] = useState<"cards" | "topology">("cards");
  const colors = bufferColors(algorithm);
  const couplings = algorithm.couplings.filter((coupling) => isEnabled(coupling, draft.params));
  const byName = Object.fromEntries(algorithm.buffers.map((info) => [info.name, info]));

  return (
    <Flex direction="column" gap="4">
      <Card size="3">
        <MemoryBar catalog={catalog} algorithm={algorithm} buffers={draft.buffers} colors={colors} />
      </Card>

      <Flex justify="between" align="end" gap="3" wrap="wrap">
        <Field label="All buffers">
          <HeuristicChips
            heuristics={catalog.heuristics}
            value={sharedHeuristic(draft)}
            onChange={(name) => onChange(withHeuristicEverywhere(catalog, algorithm, draft, name))}
          />
        </Field>
        <SegmentedControl.Root size="1" value={view} onValueChange={(value) => setView(value as typeof view)}>
          <SegmentedControl.Item value="cards" aria-label="Cards">
            <LayoutGridIcon size={14} />
          </SegmentedControl.Item>
          <SegmentedControl.Item value="topology" aria-label="Topology">
            <NetworkIcon size={14} />
          </SegmentedControl.Item>
        </SegmentedControl.Root>
      </Flex>

      {view === "cards" ? (
        <Grid columns={{ initial: "1", sm: "2", lg: "3" }} gap="3">
          {algorithm.buffers.map((info) => (
            <BufferCard
              key={info.name}
              catalog={catalog}
              info={info}
              color={colors[info.name]!}
              config={draft.buffers[info.name] ?? { capacity: info.default_capacity }}
              couplings={couplings
                .filter((coupling) => coupling.source === info.name)
                .map((coupling) => ({
                  coupling,
                  other: byName[coupling.target]!,
                  otherColor: colors[coupling.target]!,
                }))}
              onChange={(config) => onChange({ ...draft, buffers: { ...draft.buffers, [info.name]: config } })}
            />
          ))}
        </Grid>
      ) : (
        <Card size="2">
          <TopologyEditor
            catalog={catalog}
            algorithm={algorithm}
            params={draft.params}
            buffers={draft.buffers}
            onChange={(name, config) => onChange({ ...draft, buffers: { ...draft.buffers, [name]: config } })}
          />
        </Card>
      )}
    </Flex>
  );
}
