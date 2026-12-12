import { defineModule, defineModuleRoute } from "@ocelescope/core";
import { WavesIcon } from "lucide-react";
import dynamic from "next/dynamic";

// The page is built from r4pm components, which load stylesheets and reach for `document` as
// they are imported: it stays out of the server render.
const StreamingPage = dynamic(() => import("./routes/StreamingPage"), { ssr: false });

export default defineModule({
  name: "streaming",
  label: "Streaming",
  description: "Object-centric process discovery on event streams with bounded buffers and eviction heuristics",
  authors: [{ name: "Menne, Sebastian" }],
  icon: WavesIcon,
  routes: [
    defineModuleRoute({
      name: "replay",
      label: "Streaming",
      requiresOcel: true,
      component: StreamingPage,
    }),
  ],
});
