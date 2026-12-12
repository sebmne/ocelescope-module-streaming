import type { HeuristicInfo } from "../api/streaming";
import { Button, Flex, Tooltip } from "../ui";

type HeuristicChipsProps = {
  heuristics: HeuristicInfo[];
  value: string | null;
  onChange: (name: string) => void;
  /** Whether a heuristic can be chosen; one that cannot is shown greyed out. */
  isAllowed?: (heuristic: HeuristicInfo) => boolean;
};

/** The heuristics side by side, the chosen one filled; each says what it does on hover. */
export function HeuristicChips({ heuristics, value, onChange, isAllowed = () => true }: HeuristicChipsProps) {
  return (
    <Flex gap="1" wrap="wrap" role="radiogroup">
      {heuristics.map((heuristic) => {
        const allowed = isAllowed(heuristic);
        const chosen = heuristic.name === value;
        return (
          <Tooltip
            key={heuristic.name}
            content={allowed ? heuristic.description : "Needs object types and activities in its keys"}
          >
            <Button
              size="1"
              role="radio"
              aria-checked={chosen}
              variant={chosen ? "solid" : "soft"}
              color={chosen ? undefined : "gray"}
              disabled={!allowed}
              onClick={() => onChange(heuristic.name)}
            >
              {heuristic.label}
            </Button>
          </Tooltip>
        );
      })}
    </Flex>
  );
}
