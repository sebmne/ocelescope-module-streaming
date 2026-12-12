import { Theme } from "@r4pm/components/ui";
import type { ReactNode } from "react";

/** The module's look, nested in the r4pm Theme that Ocelescope wraps the app in. */
export default function StreamingTheme({ children }: { children: ReactNode }) {
  return (
    <Theme accentColor="blue" radius="medium" scaling="100%" panelBackground="solid" hasBackground={false}>
      {children}
    </Theme>
  );
}
