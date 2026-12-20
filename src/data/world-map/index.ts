import world from "./world.json";
export type Art = {
  src: string;
  thumbnail: string;
  width: number;
  height: number;
  sourceWidth: number;
  sourceHeight: number;
  sha256: string;
  kind: "concept" | "in-game";
  caption: string;
  approved: boolean;
};
export type Region = {
  id: string;
  name: string;
  continent: string;
  map: { x: number; y: number };
  label: string;
  mobileLabel?: string;
  status: "built" | "partial" | "horizon" | "unbuilt" | "idea";
  basis: "canon" | "proposal" | "idea";
  act: string;
  weather: string[];
  blurb: string;
  note?: string;
  conceptNote?: string;
  captureNote?: string;
  showFromZoom: number;
  parent?: string;
  art: Art[];
};
const files = import.meta.glob<Region>("./regions/*.json", {
  eager: true,
  import: "default",
});
const order = new Map(world.regions.map((id, i) => [id, i]));
export const regions = Object.values(files).sort(
  (a, b) =>
    (order.get(a.id) ?? 100) - (order.get(b.id) ?? 100) ||
    a.id.localeCompare(b.id),
);
export const worldMap = world;
export const statusLabels = {
  built: "Built",
  partial: "Partial",
  horizon: "Horizon only",
  unbuilt: "Unbuilt",
  idea: "Idea",
};
