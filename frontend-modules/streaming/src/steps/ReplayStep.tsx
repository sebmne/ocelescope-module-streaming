import type { Catalog, ReplaySummary } from "../api/streaming";
import { ReplayView, STATE_COLORS } from "../components/ReplayView";
import { findAlgorithm } from "../lib/config";
import { ModelIcon } from "../lib/models";
import { Badge, Button, Card, Flex, Grid, Text } from "../ui";

type ReplayStepProps = {
  catalog: Catalog;
  replays: ReplaySummary[];
  selectedId: string | null;
  onSelect: (id: string) => void;
};

/** The replays so far, and the chosen one live. */
export default function ReplayStep({ catalog, replays, selectedId, onSelect }: ReplayStepProps) {
  return (
    <Grid columns={{ initial: "1", md: "220px minmax(0, 1fr)" }} gap="3" align="start">
      <Card size="1">
        <Flex direction="column" gap="1">
          {replays.map((replay) => {
            const model = findAlgorithm(catalog, replay.algorithm)?.model_label ?? "";
            return (
              <Button
                key={replay.id}
                variant={replay.id === selectedId ? "soft" : "ghost"}
                color={replay.id === selectedId ? undefined : "gray"}
                onClick={() => onSelect(replay.id)}
                style={{ justifyContent: "space-between", margin: 0, height: "auto", padding: "6px 8px" }}
              >
                <Flex align="center" gap="2" minWidth="0">
                  <ModelIcon model={model} size={14} />
                  <Text size="1" truncate>
                    {new Date(replay.created_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                  </Text>
                </Flex>
                <Badge size="1" color={STATE_COLORS[replay.state]}>
                  {replay.state === "running" && replay.total
                    ? `${Math.floor((100 * replay.position) / replay.total)}%`
                    : replay.state}
                </Badge>
              </Button>
            );
          })}
        </Flex>
      </Card>
      {selectedId && <ReplayView key={selectedId} catalog={catalog} replayId={selectedId} />}
    </Grid>
  );
}
