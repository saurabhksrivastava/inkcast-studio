import type { CastMember, Clip, Project, SceneSpan, Track } from "./types";

export const POSITION_X: Record<string, number> = {
  offleft: -0.18,
  left: 0.22,
  center: 0.5,
  right: 0.78,
  offright: 1.18,
};

export interface StageTransform {
  x: number;
  y: number;
  scale: number;
  flip: boolean;
  z: number;
}

export interface SceneLayout {
  characters: Record<string, StageTransform>;
  props: Record<string, StageTransform>;
}

export interface StageItem {
  kind: "character" | "prop";
  id: string;
  transform: StageTransform;
  box: { x: number; y: number; w: number; h: number };
}

export function namedX(position?: string | null): number {
  return POSITION_X[position || "center"] ?? 0.5;
}

export function defaultCharacterTransform(member: CastMember, index = 0): StageTransform {
  return {
    x: namedX(member.position),
    y: 0.96,
    scale: member.scale || 1,
    flip: Boolean(member.flip),
    z: 10 + index,
  };
}

export function defaultPropTransform(prop: { id: string; position: string }, index = 0): StageTransform {
  return {
    x: namedX(prop.position),
    y: 0.78,
    scale: 0.42,
    flip: false,
    z: index,
  };
}

export function clampTransform(raw: Partial<StageTransform> | undefined, fallback: StageTransform): StageTransform {
  return {
    x: Number(raw?.x ?? fallback.x),
    y: Number(raw?.y ?? fallback.y),
    scale: Math.max(0.15, Math.min(2.5, Number(raw?.scale ?? fallback.scale))),
    flip: Boolean(raw?.flip ?? fallback.flip),
    z: Math.round(Number(raw?.z ?? fallback.z)),
  };
}

export function timelineScenes(project: Project): SceneSpan[] {
  return project.timeline.scenes || project.scenes || [];
}

export function sceneIndexAt(project: Project, time: number): number {
  const scenes = timelineScenes(project);
  if (!scenes.length) return 0;
  const found = scenes.findIndex((scene) => time >= scene.start && time < scene.end);
  if (found >= 0) return found;
  if (time < scenes[0].start) return 0;
  return scenes.length - 1;
}

export function layoutForScene(project: Project, sceneIndex: number): SceneLayout {
  const stored = project.stageLayouts?.[sceneIndex] || timelineScenes(project)[sceneIndex]?.layout;
  return {
    characters: { ...(stored?.characters || {}) },
    props: { ...(stored?.props || {}) },
  };
}

export function ensureSceneLayout(project: Project, sceneIndex: number): SceneLayout {
  if (!project.stageLayouts) project.stageLayouts = [];
  while (project.stageLayouts.length <= sceneIndex) {
    project.stageLayouts.push({ characters: {}, props: {} });
  }
  const layout = project.stageLayouts[sceneIndex] || { characters: {}, props: {} };
  layout.characters = layout.characters || {};
  layout.props = layout.props || {};
  project.stageLayouts[sceneIndex] = layout;
  return layout;
}

function ease(t: number): number {
  const x = Math.max(0, Math.min(1, t));
  return x * x * (3 - 2 * x);
}

function lerpTransform(start: StageTransform, end: StageTransform, t: number): StageTransform {
  const amount = ease(t);
  return {
    x: start.x + (end.x - start.x) * amount,
    y: start.y + (end.y - start.y) * amount,
    scale: start.scale + (end.scale - start.scale) * amount,
    flip: t >= 1 ? end.flip : start.flip,
    z: t >= 0.5 ? end.z : start.z,
  };
}

function trackFor(project: Project, member: CastMember): Track | undefined {
  return (project.timeline.tracks || []).find(
    (track) => track.characterId === member.characterId || track.id === member.id
  );
}

export function characterTransformAt(project: Project, member: CastMember, time: number): StageTransform {
  const index = Math.max(0, project.cast.findIndex((item) => item.id === member.id));
  const sceneIndex = sceneIndexAt(project, time);
  const layout = layoutForScene(project, sceneIndex);
  const stored = layout.characters[member.id] || layout.characters[member.characterId];
  const base = clampTransform(stored, defaultCharacterTransform(member, index));
  const scenes = timelineScenes(project);
  const scene = scenes[sceneIndex];
  const sceneStart = scene?.start ?? 0;
  const sceneEnd = scene?.end ?? 1e9;
  const keys: { t: number; transform: StageTransform }[] = [{ t: sceneStart, transform: base }];
  for (const clip of trackFor(project, member)?.clips || []) {
    if (clip.start < sceneStart - 0.001 || clip.start >= sceneEnd || !clip.stage) continue;
    keys.push({ t: clip.start, transform: clampTransform(clip.stage, base) });
  }
  keys.sort((a, b) => a.t - b.t);
  if (keys.length === 1 || time <= keys[0].t) return keys[0].transform;
  if (time >= keys[keys.length - 1].t) return keys[keys.length - 1].transform;
  for (let i = 0; i < keys.length - 1; i += 1) {
    const left = keys[i];
    const right = keys[i + 1];
    if (time >= left.t && time <= right.t) {
      return lerpTransform(left.transform, right.transform, (time - left.t) / Math.max(0.001, right.t - left.t));
    }
  }
  return base;
}

export function propTransformAt(
  project: Project,
  prop: { id: string; position: string },
  time: number,
  index = 0
): StageTransform {
  const layout = layoutForScene(project, sceneIndexAt(project, time));
  return clampTransform(layout.props[prop.id], defaultPropTransform(prop, index));
}

export function hasCustomLayout(project: Project, member?: CastMember): boolean {
  const layouts = project.stageLayouts || [];
  if (!member) {
    return layouts.some((item) => item && (Object.keys(item.characters || {}).length || Object.keys(item.props || {}).length));
  }
  if (layouts.some((item) => item?.characters?.[member.id] || item?.characters?.[member.characterId])) return true;
  return Boolean(trackFor(project, member)?.clips.some((clip) => clip.stage));
}

export function writeStageTransform(
  project: Project,
  kind: "character" | "prop",
  id: string,
  time: number,
  transform: StageTransform,
  keyframe: boolean
): void {
  const sceneIndex = sceneIndexAt(project, time);
  const layout = ensureSceneLayout(project, sceneIndex);
  if (kind === "prop") {
    layout.props[id] = transform;
    return;
  }
  const active = clipAtTime(project, time);
  if (keyframe && active && (active.track.characterId === id || active.track.id === id)) {
    active.clip.stage = transform;
  } else {
    layout.characters[id] = transform;
  }
  const member = project.cast.find((item) => item.id === id || item.characterId === id);
  if (member) {
    member.scale = transform.scale;
    member.flip = transform.flip;
  }
}

export function clipAtTime(project: Project, time: number): { track: Track; clip: Clip } | null {
  for (const track of project.timeline.tracks || []) {
    const clip = track.clips.find((item) => time >= item.start && time < item.start + item.duration);
    if (clip) return { track, clip };
  }
  return null;
}

export function snapValue(value: number, guides: number[], threshold = 0.018): { value: number; guide: number | null } {
  let best: number | null = null;
  let dist = threshold;
  for (const guide of guides) {
    const delta = Math.abs(value - guide);
    if (delta <= dist) {
      dist = delta;
      best = guide;
    }
  }
  return best == null ? { value, guide: null } : { value: best, guide: best };
}
