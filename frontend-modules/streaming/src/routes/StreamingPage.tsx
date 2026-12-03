import { useCurrentOcel } from "@ocelescope/core";
import { useQueryClient } from "@tanstack/react-query";
import { ActivityIcon, ArrowLeftIcon, ArrowRightIcon, BoxesIcon, DatabaseIcon, PlayIcon } from "lucide-react";
import { useState } from "react";
import {
  type Catalog,
  getListReplaysQueryKey,
  useGetCatalog,
  useListReplays,
  useStartReplay,
} from "../api/streaming";
import { type Draft, defaultDraft, findAlgorithm, SPEEDS, splitLabel, toReplayConfig } from "../lib/config";
import BuffersStep from "../steps/BuffersStep";
import ModelStep from "../steps/ModelStep";
import ReplayStep from "../steps/ReplayStep";
import { AsyncBoundary, Button, Flex, Page, SegmentedControl, Stepper, Switch, Text, Tooltip } from "../ui";

const TITLE = "Streaming";

/**
 * Streaming discovery in three steps: the model to discover, the buffers it keeps under a memory
 * budget, and the live replay of the current OCEL.
 */
export default function StreamingPage() {
  const catalog = useGetCatalog();
  if (catalog.data) return <StreamingWizard catalog={catalog.data} />;
  return (
    <Page title={TITLE}>
      <AsyncBoundary<Catalog>
        status={catalog}
        loadingLabel="Loading the algorithms…"
        errorTitle="The streaming backend is not reachable"
        onRetry={() => void catalog.refetch()}
      >
        {() => null}
      </AsyncBoundary>
    </Page>
  );
}

const MODEL = 0;
const BUFFERS = 1;
const REPLAY = 2;

function StreamingWizard({ catalog }: { catalog: Catalog }) {
  const [draft, setDraft] = useState<Draft>(() => defaultDraft(catalog.algorithms[0]!));
  const [step, setStep] = useState(MODEL);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const replays = useListReplays({ query: { staleTime: 0, refetchInterval: 2000 } });
  const algorithm = findAlgorithm(catalog, draft.algorithm);
  const shownId = selectedId ?? replays.data?.[0]?.id ?? null;

  const showReplay = (id: string) => {
    setSelectedId(id);
    setStep(REPLAY);
  };

  return (
    <Page
      title={TITLE}
      actions={
        <Stepper
          current={step}
          onChange={setStep}
          steps={[
            { label: "Model", icon: <BoxesIcon size={16} />, isDone: true, isLocked: false },
            { label: "Buffers", icon: <DatabaseIcon size={16} />, isDone: shownId !== null, isLocked: !algorithm },
            { label: "Replay", icon: <ActivityIcon size={16} />, isDone: false, isLocked: shownId === null },
          ]}
        />
      }
    >
      {step === MODEL && <ModelStep catalog={catalog} draft={draft} onChange={setDraft} />}
      {step === BUFFERS && algorithm && (
        <BuffersStep catalog={catalog} algorithm={algorithm} draft={draft} onChange={setDraft} />
      )}
      {step === REPLAY && (
        <ReplayStep catalog={catalog} replays={replays.data ?? []} selectedId={shownId} onSelect={setSelectedId} />
      )}

      <Flex justify="between" align="center" gap="3" wrap="wrap">
        <Button variant="soft" color="gray" disabled={step === MODEL} onClick={() => setStep(step - 1)}>
          <ArrowLeftIcon size={16} />
          Back
        </Button>
        {step === MODEL && (
          <Button onClick={() => setStep(BUFFERS)}>
            Buffers
            <ArrowRightIcon size={16} />
          </Button>
        )}
        {step === BUFFERS && (
          <StartControls draft={draft} onDraft={setDraft} name={algorithm && splitLabel(algorithm.label).title} onStarted={showReplay} />
        )}
        {step === REPLAY && (
          <Button variant="soft" onClick={() => setStep(BUFFERS)}>
            <DatabaseIcon size={16} />
            New replay
          </Button>
        )}
      </Flex>
    </Page>
  );
}

type StartControlsProps = {
  draft: Draft;
  onDraft: (draft: Draft) => void;
  name?: string;
  onStarted: (id: string) => void;
};

/** The pace of the replay, whether to record buffer fill, and the start. */
function StartControls({ draft, onDraft, name, onStarted }: StartControlsProps) {
  const { id: ocelId } = useCurrentOcel();
  const queryClient = useQueryClient();
  const start = useStartReplay({
    mutation: {
      onSuccess: (replay) => {
        queryClient.invalidateQueries({ queryKey: getListReplaysQueryKey() });
        onStarted(replay.id);
      },
    },
  });
  const error = start.error as { response?: { data?: { detail?: unknown } } } | null;
  return (
    <Flex align="center" gap="3" wrap="wrap">
      {error && (
        <Text size="1" color="red" role="alert">
          {typeof error.response?.data?.detail === "string" ? error.response.data.detail : "The replay could not start"}
        </Text>
      )}
      <Tooltip content="Record the fill of every buffer">
        <Text as="label" size="2" color="gray">
          <Flex gap="2" align="center">
            <Switch
              size="1"
              checked={draft.trackBuffers}
              onCheckedChange={(trackBuffers) => onDraft({ ...draft, trackBuffers })}
            />
            Fill
          </Flex>
        </Text>
      </Tooltip>
      <SegmentedControl.Root
        size="1"
        value={String(draft.speed)}
        onValueChange={(speed) => onDraft({ ...draft, speed: Number(speed) })}
      >
        {SPEEDS.map((speed) => (
          <SegmentedControl.Item key={speed.value} value={speed.value}>
            {speed.label}
          </SegmentedControl.Item>
        ))}
      </SegmentedControl.Root>
      <Button
        disabled={!ocelId}
        loading={start.isPending}
        onClick={() => ocelId && start.mutate({ data: toReplayConfig(draft, ocelId, name) })}
      >
        <PlayIcon size={16} />
        Start replay
      </Button>
    </Flex>
  );
}
