import { InfoIcon } from "lucide-react";
import { Field, Flex, SegmentedControl, Switch, TextField, Tooltip } from "../ui";

type Property = {
  type?: string;
  title?: string;
  description?: string;
  minimum?: number;
  maximum?: number;
  exclusiveMinimum?: number;
  enum?: string[];
};

type ParamsFieldsProps = {
  schema: Record<string, unknown>;
  values: Record<string, unknown>;
  onChange: (values: Record<string, unknown>) => void;
};

/** Inputs for the flat parameter models (numbers, integers, booleans, choices) of algorithms and heuristics. */
export function ParamsFields({ schema, values, onChange }: ParamsFieldsProps) {
  const entries = Object.entries((schema.properties ?? {}) as Record<string, Property>);
  if (entries.length === 0) return null;
  const set = (key: string, value: unknown) => onChange({ ...values, [key]: value });

  return (
    <Flex gap="4" align="end" wrap="wrap">
      {entries.map(([key, property]) => {
        const label = <Label title={property.title ?? key} description={property.description} />;
        if (property.enum) {
          return (
            <Field key={key} label={label}>
              <SegmentedControl.Root
                size="1"
                value={String(values[key] ?? property.enum[0])}
                onValueChange={(value) => set(key, value)}
              >
                {property.enum.map((option) => (
                  <SegmentedControl.Item key={option} value={option}>
                    {option.replaceAll("_", " ")}
                  </SegmentedControl.Item>
                ))}
              </SegmentedControl.Root>
            </Field>
          );
        }
        if (property.type === "boolean") {
          return (
            <Field key={key} label={label}>
              <Flex height="24px" align="center">
                <Switch checked={Boolean(values[key])} onCheckedChange={(checked) => set(key, checked)} />
              </Flex>
            </Field>
          );
        }
        const isNumber = property.type === "integer" || property.type === "number";
        return (
          <Field key={key} label={label}>
            <TextField.Root
              size="1"
              style={{ width: isNumber ? 88 : 140 }}
              type={isNumber ? "number" : "text"}
              min={property.minimum ?? property.exclusiveMinimum}
              max={property.maximum}
              step={property.type === "number" ? 0.05 : 1}
              value={String(values[key] ?? "")}
              onChange={(event) => set(key, isNumber ? Number(event.target.value) : event.target.value)}
            />
          </Field>
        );
      })}
    </Flex>
  );
}

function Label({ title, description }: { title: string; description?: string }) {
  if (!description) return title;
  return (
    <Tooltip content={description}>
      <Flex as="span" align="center" gap="1">
        {title}
        <InfoIcon size={12} aria-hidden />
      </Flex>
    </Tooltip>
  );
}
