import { ArrowRightLeftIcon, CalendarIcon, EyeIcon, InfoIcon, TagIcon } from "lucide-react";
import { BufferDot } from "../components/BufferDot";
import type { Catalog, StreamOptions } from "../api/streaming";
import { ParamsFields } from "../components/ParamsFields";
import { bufferColors, type Draft, defaultDraft, findAlgorithm, splitLabel } from "../lib/config";
import { ModelIcon } from "../lib/models";
import { Badge, CardSelector, CardSelectorContent, CheckboxCards, Field, Flex, Text, Tooltip } from "../ui";

const ITEMS: { key: keyof StreamOptions; label: string; icon: React.ReactNode }[] = [
  { key: "events", label: "Events", icon: <CalendarIcon size={16} /> },
  { key: "o2o_updates", label: "O2O updates", icon: <ArrowRightLeftIcon size={16} /> },
  { key: "attribute_updates", label: "Attribute updates", icon: <TagIcon size={16} /> },
];

type ModelStepProps = {
  catalog: Catalog;
  draft: Draft;
  onChange: (draft: Draft) => void;
};

/** Which model to discover, by whose algorithm, and from which items of the stream. */
export default function ModelStep({ catalog, draft, onChange }: ModelStepProps) {
  const algorithm = findAlgorithm(catalog, draft.algorithm);
  const colors = bufferColors(algorithm);
  const hasParams = Object.keys((algorithm?.params_schema.properties ?? {}) as object).length > 0;
  return (
    <CardSelector<string>
      aria-label="Model"
      columns={catalog.algorithms.length === 4 ? 2 : 3}
      value={draft.algorithm}
      onValueChange={(key) => {
        const next = findAlgorithm(catalog, key);
        if (next && key !== draft.algorithm) onChange(defaultDraft(next, draft));
      }}
      options={catalog.algorithms.map((option) => {
        const { title, authors } = splitLabel(option.label);
        return {
          value: option.key,
          title,
          description: [option.model_label, authors].filter(Boolean).join(" · "),
          icon: <ModelIcon model={option.model_label} />,
        };
      })}
    >
      {algorithm && (
        <CardSelectorContent>
          <Flex direction="column" gap="4">
            <Field
              label={
                <Tooltip content={algorithm.description}>
                  <Flex as="span" align="center" gap="1">
                    Buffers
                    <InfoIcon size={12} aria-hidden />
                  </Flex>
                </Tooltip>
              }
            >
              <Flex gap="2" wrap="wrap">
                {algorithm.buffers.map((buffer) => (
                  <Tooltip key={buffer.name} content={buffer.description}>
                    <Badge variant="surface" color="gray" size="2">
                      <BufferDot color={colors[buffer.name]!} />
                      {buffer.label}
                      {buffer.holds_model && <EyeIcon size={12} aria-label="read by emit" />}
                    </Badge>
                  </Tooltip>
                ))}
              </Flex>
            </Field>
            {hasParams && (
              <ParamsFields
                schema={algorithm.params_schema}
                values={draft.params}
                onChange={(params) => onChange({ ...draft, params })}
              />
            )}
            <Field label="Stream">
              <CheckboxCards.Root
                size="1"
                columns={{ initial: "1", sm: "3" }}
                value={ITEMS.filter((item) => draft.stream[item.key]).map((item) => item.key)}
                onValueChange={(chosen) =>
                  onChange({
                    ...draft,
                    stream: Object.fromEntries(ITEMS.map((item) => [item.key, chosen.includes(item.key)])),
                  })
                }
              >
                {ITEMS.map((item) => (
                  <CheckboxCards.Item key={item.key} value={item.key}>
                    <Flex gap="2" align="center">
                      {item.icon}
                      <Text size="2">{item.label}</Text>
                    </Flex>
                  </CheckboxCards.Item>
                ))}
              </CheckboxCards.Root>
            </Field>
          </Flex>
        </CardSelectorContent>
      )}
    </CardSelector>
  );
}
