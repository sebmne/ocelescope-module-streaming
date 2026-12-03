import { Visualization, type VisualizationsType } from "@ocelescope/resources";
import { useQueryClient } from "@tanstack/react-query";
import { CheckIcon, PauseIcon, PlayIcon, SaveIcon, SquareIcon } from "lucide-react";
import { useEffect } from "react";
import {
  type Catalog,
  getGetReplayModelQueryKey,
  getGetReplayQueryKey,
  type ReplayStatus,
  useControlReplay,
  useGetReplay,
  useGetReplayModel,
  useSaveReplayModel,
} from "../api/streaming";
import { bufferColors, findAlgorithm, formatCount, SPEEDS } from "../lib/config";
import { ModelIcon } from "../lib/models";
import { Badge, Box, Callout, Card, Flex, IconButton, Progress, SegmentedControl, Spinner, Text, Tooltip } from "../ui";
import { BufferFill } from "./BufferFill";

const ACTIVE = new Set(["starting", "running", "paused"]);

export const STATE_COLORS = {
  starting: "gray",
  running: "blue",
  paused: "amber",
  finished: "green",
  cancelled: "gray",
  failed: "red",
} as const;

/** A live replay: controls, progress, the fill of every buffer and the current model. */
export function ReplayView({ catalog, replayId }: { catalog: Catalog; replayId: string }) {
  const queryClient = useQueryClient();
  const status = useGetReplay(replayId, {
    query: { staleTime: 0, refetchInterval: (query) => (isActive(query.state.data) ? 500 : false) },
  });
  const model = useGetReplayModel(replayId, {
    query: { staleTime: 0, refetchInterval: status.data?.state === "running" ? 1500 : false },
  });

  // Fetch the final model once the replay stops.
  const state = status.data?.state;
  useEffect(() => {
    if (state && !ACTIVE.has(state)) {
      queryClient.invalidateQueries({ queryKey: getGetReplayModelQueryKey(replayId) });
    }
  }, [state, replayId, queryClient]);

  if (!status.data) {
    return (
      <Flex justify="center" p="6">
        <Spinner size="3" />
      </Flex>
    );
  }
  const replay = status.data;
  const algorithm = findAlgorithm(catalog, replay.algorithm);
  const colors = bufferColors(algorithm);
  const label = (path: string) => {
    const [name, ...rest] = path.split("/");
    const buffer = algorithm?.buffers.find((b) => b.name === name);
    return rest.length ? rest.join("/") : (buffer?.label ?? name ?? path);
  };

  return (
    <Flex direction="column" gap="3" minWidth="0">
      <ReplayToolbar replay={replay} />
      {replay.error && (
        <Callout.Root color="red">
          <Callout.Text>{replay.error}</Callout.Text>
        </Callout.Root>
      )}
      <BufferFill buffers={replay.buffers} fill={replay.fill} colors={colors} label={label} />
      <Card size="1" style={{ padding: 0 }}>
        <Box position="relative" style={{ height: "max(480px, calc(100vh - 420px))" }}>
          {model.data ? (
            <>
              <Badge
                variant="surface"
                color="gray"
                size="2"
                style={{ position: "absolute", top: 8, left: 8, zIndex: 2 }}
              >
                <ModelIcon model={model.data.model_label} size={14} />
                {model.data.model_label} · item {formatCount(model.data.position)}
              </Badge>
              <Visualization
                key={nodeCount(model.data.visualization)}
                visualization={model.data.visualization as VisualizationsType}
              />
            </>
          ) : (
            <Flex height="100%" align="center" justify="center">
              <Spinner />
            </Flex>
          )}
        </Box>
      </Card>
    </Flex>
  );
}

/**
 * The number of nodes of a drawn model. The viewer fits its view only when it is mounted, so it is
 * mounted again when the model grows or shrinks; otherwise the user's pan and zoom are kept.
 */
function nodeCount(visualization: Record<string, unknown>): number {
  return Array.isArray(visualization.nodes) ? visualization.nodes.length : 0;
}

function isActive(replay: ReplayStatus | undefined) {
  return replay === undefined || ACTIVE.has(replay.state);
}

function ReplayToolbar({ replay }: { replay: ReplayStatus }) {
  const queryClient = useQueryClient();
  const control = useControlReplay({
    mutation: { onSuccess: (data) => queryClient.setQueryData(getGetReplayQueryKey(replay.id), data) },
  });
  const save = useSaveReplayModel();
  const send = (action: "pause" | "resume" | "cancel" | "speed", speed?: number) =>
    control.mutate({ replayId: replay.id, data: { action, speed } });
  const active = ACTIVE.has(replay.state);
  const progress = replay.total ? (100 * replay.position) / replay.total : 0;

  return (
    <Card size="2">
      <Flex align="center" gap="4" wrap="wrap">
        <Flex direction="column" gap="1" style={{ flex: "1 1 280px" }} minWidth="0">
          <Flex align="center" gap="2" minWidth="0">
            <Text size="3" weight="bold" truncate>
              {replay.name}
            </Text>
            <Badge color={STATE_COLORS[replay.state]}>{replay.state}</Badge>
          </Flex>
          <Progress value={progress} size="2" color={STATE_COLORS[replay.state]} />
          <Flex gap="3" wrap="wrap">
            <Text size="1" color="gray">
              {formatCount(replay.position)} / {formatCount(replay.total)} items
            </Text>
            {replay.items_per_second !== null && (
              <Text size="1" color="gray">
                {formatCount(replay.items_per_second)}/s
              </Text>
            )}
            <Text size="1" color="gray">
              {formatCount(replay.memory)} entries
            </Text>
          </Flex>
        </Flex>
        <Flex align="center" gap="2">
          <SegmentedControl.Root
            size="1"
            value={String(replay.speed)}
            onValueChange={(value) => active && send("speed", Number(value))}
          >
            {SPEEDS.map((speed) => (
              <SegmentedControl.Item key={speed.value} value={speed.value}>
                {speed.label}
              </SegmentedControl.Item>
            ))}
          </SegmentedControl.Root>
          {replay.state === "paused" ? (
            <Tooltip content="Resume">
              <IconButton variant="soft" onClick={() => send("resume")} aria-label="Resume">
                <PlayIcon size={16} />
              </IconButton>
            </Tooltip>
          ) : (
            <Tooltip content="Pause">
              <IconButton
                variant="soft"
                disabled={replay.state !== "running"}
                onClick={() => send("pause")}
                aria-label="Pause"
              >
                <PauseIcon size={16} />
              </IconButton>
            </Tooltip>
          )}
          <Tooltip content="Stop">
            <IconButton variant="soft" color="gray" disabled={!active} onClick={() => send("cancel")} aria-label="Stop">
              <SquareIcon size={16} />
            </IconButton>
          </Tooltip>
          <Tooltip content={save.isSuccess ? "Saved as a resource" : "Save the model as a resource"}>
            <IconButton
              variant="soft"
              color={save.isSuccess ? "green" : "gray"}
              loading={save.isPending}
              onClick={() => save.mutate({ replayId: replay.id })}
              aria-label="Save model"
            >
              {save.isSuccess ? <CheckIcon size={16} /> : <SaveIcon size={16} />}
            </IconButton>
          </Tooltip>
        </Flex>
      </Flex>
    </Card>
  );
}
