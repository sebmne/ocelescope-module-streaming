import { Flex, Text } from "@r4pm/components/ui";
import type { ReactNode } from "react";

/** A labelled part of a form. */
export default function Field({ label, children }: { label: ReactNode; children: ReactNode }) {
  return (
    <Flex direction="column" gap="1" minWidth="0">
      <Text size="1" weight="medium" color="gray">
        {label}
      </Text>
      {children}
    </Flex>
  );
}
