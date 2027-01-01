export type Emotion = "neutral" | "happy" | "angry" | "sad" | "surprised";

export interface VoiceInfo {
  id: string;
  name: string;
  engine: string;
  language: string;
  gender?: string | null;
  supportsEmotion?: boolean;
  supportsClone?: boolean;
}

export interface EngineStatus {
  id: string;
  name: string;
  available: boolean;
  neural: boolean;
  voices: VoiceInfo[];
}

export interface CharacterMeta {
  id: string;
  name: string;
  folder: string;
  preview: string;
  defaultVoice?: string;
  custom?: boolean;
  visemeMap?: Record<string, string>;
  layers?: Record<string, any>;
  recipe?: CharacterRecipe;
  hairMode?: "back" | "front";
  hands?: Record<string, { left: number[]; right: number[] }>;
}

export interface CharacterRecipe {
  bodyType: string;
  height: string;
  age: string;
  presentation: string;
  skin: string;
  face: string;
  eyes: string;
  brows: string;
  nose: string;
  facialHair: string;
  glasses: string;
  hair: string;
  hairColor: string;
  attire: string;
  attireColor: string;
  pattern: string;
  footwear: string;
  footwearColor: string;
  headwear: string;
  accessory: string;
}

export interface BackgroundFit {
  mode: "fit" | "fill" | "stretch";
  x: number;
  y: number;
  zoom: number;
}

export interface BackgroundMeta {
  id: string;
  name: string;
  path: string;
  custom?: boolean;
}

export interface PropMeta {
  id: string;
  name: string;
  path: string;
  file?: string;
  category?: string;
  custom?: boolean;
}

export interface AudioAsset {
  id: string;
  name: string;
  path: string;
  file?: string;
}

export interface TemplateMeta {
  id: string;
  name: string;
  script?: string;
}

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

export interface CastMember {
  id: string;
  characterId: string;
  name: string;
  voice: string;
  engine: string;
  position: string;
  scale: number;
  flip?: boolean;
  heldProp?: { id: string; hand: "left" | "right" } | null;
}

export interface Clip {
  id: string;
  lineId: string;
  sceneId?: string;
  start: number;
  duration: number;
  audio?: string;
  text: string;
  emotion: string;
  action: string;
  enter?: string | null;
  exit?: string | null;
  position?: string | null;
  stage?: StageTransform | null;
  visemes?: { start: number; end: number; value: string }[];
  waveform?: number[];
  engine?: string;
  voice?: string;
  speed?: number;
  pitch?: number;
}

export interface AudioClip {
  id: string;
  kind: "music" | "sfx";
  assetId: string;
  audio: string;
  start: number;
  duration: number;
  volume: number;
  loop?: boolean;
}

export interface SceneSpan {
  id: string;
  title: string;
  background: string;
  backgroundFit?: BackgroundFit;
  camera: { zoom: number; panX: number; panY: number };
  props: { id: string; position: string }[];
  music?: string | null;
  layout?: SceneLayout;
  start: number;
  end: number;
}

export interface Track {
  id: string;
  characterId: string;
  name: string;
  position: string;
  clips: Clip[];
}

export interface ProjectSettings {
  defaultEngine: string;
  sampleRate: number;
  burnSubtitles?: boolean;
  exportSrt?: boolean;
}

export interface Project {
  version: number;
  id: string;
  name: string;
  width: number;
  height: number;
  fps: number;
  script: string;
  background: string;
  backgroundFit?: BackgroundFit;
  camera: { zoom: number; panX: number; panY: number };
  cast: CastMember[];
  lines: Record<string, unknown>[];
  scenes?: SceneSpan[];
  props?: { id: string; position: string }[];
  stageLayouts?: SceneLayout[];
  timeline: { duration: number; tracks: Track[]; audio?: AudioClip[]; scenes?: SceneSpan[] };
  settings: ProjectSettings;
  parseErrors?: string[];
}

export interface SetupStatus {
  ffmpeg: boolean;
  espeak: boolean;
  rhubarb: boolean;
  kokoro: boolean;
  piper: boolean;
  python: boolean;
  platform: string;
  offlineReady: boolean;
}

export interface Job {
  id: string;
  status: "running" | "done" | "error";
  message: string;
  progress: number;
  result?: unknown;
}

export interface AppSettings {
  defaultEngine: string;
  sampleRate: number;
  burnSubtitles: boolean;
  exportSrt: boolean;
  autosaveSeconds: number;
  githubToken?: string;
}

export type UpdateEvent =
  | { type: "checking"; manual: boolean }
  | { type: "available"; version: string; currentVersion: string; notes: string; manual: boolean }
  | { type: "not-available"; version: string; manual: boolean }
  | { type: "progress"; percent: number }
  | { type: "downloaded"; version: string }
  | { type: "error"; message: string; manual: boolean }
  | { type: "disabled"; message: string; manual: boolean };

export interface LibraryPayload {
  characters: CharacterMeta[];
  backgrounds: BackgroundMeta[];
  props: PropMeta[];
  audio: { music: AudioAsset[]; sfx: AudioAsset[] };
  templates: TemplateMeta[];
  engines: EngineStatus[];
}

export interface RecoveryStatus {
  available: boolean;
  savedAt?: number;
  name?: string;
  id?: string;
  project?: Project;
}
