import { Box, Flex, Heading } from "@r4pm/components/ui";
import type { ReactNode } from "react";
import StreamingTheme from "./StreamingTheme";

type PageProps = {
  title: string;
  /** Shown opposite the title, e.g. the steps. */
  actions?: ReactNode;
  children?: ReactNode;
};

export default function Page({ title, actions, children }: PageProps) {
  return (
    <StreamingTheme>
      <Box p="4">
        <Flex direction="column" gap="4">
          <Flex align="center" justify="between" gap="3" wrap="wrap">
            <Heading size="7" weight="bold" style={{ letterSpacing: "-0.01em" }}>
              {title}
            </Heading>
            {actions}
          </Flex>
          {children}
        </Flex>
      </Box>
    </StreamingTheme>
  );
}
