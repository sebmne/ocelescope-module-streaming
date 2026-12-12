import { BinaryIcon, ClockIcon, ListTreeIcon, type LucideIcon, NetworkIcon, WorkflowIcon } from "lucide-react";

/** The icon of the model an algorithm discovers. */
const ICONS: Record<string, LucideIcon> = {
  "OC-DFG": WorkflowIcon,
  OCPN: NetworkIcon,
  TOTeM: ClockIcon,
  OCPT: ListTreeIcon,
};

export function ModelIcon({ model, size = 20 }: { model: string; size?: number }) {
  const Icon = ICONS[model] ?? BinaryIcon;
  return <Icon size={size} />;
}
