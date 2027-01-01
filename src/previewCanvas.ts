import { api } from "./api";
import {
  POSITION_X,
  characterTransformAt,
  hasCustomLayout,
  propTransformAt,
  type StageItem,
  type StageTransform,
} from "./stageLayout";
import type { BackgroundFit, BackgroundMeta, CharacterMeta, Clip, Project, PropMeta, SceneSpan, Track } from "./types";

type LayerCache = Map<string, HTMLImageElement>;

export interface PreviewSelection {
  kind: "character" | "prop";
  id: string;
}

function loadImage(src: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error(`Failed to load ${src}`));
    img.src = src;
  });
}

function visemeAt(clip: Clip | undefined, localTime: number): string {
  if (!clip?.visemes) return "X";
  for (const cue of clip.visemes) {
    if (cue.start <= localTime && localTime < cue.end) return cue.value || "X";
  }
  return "X";
}

function ease(t: number): number {
  const x = Math.max(0, Math.min(1, t));
  return x * x * (3 - 2 * x);
}

function activeClip(track: Track | undefined, time: number): Clip | undefined {
  return track?.clips.find((clip) => time >= clip.start && time < clip.start + clip.duration);
}

function sceneAt(project: Project, time: number): SceneSpan | null {
  const scenes = project.timeline.scenes || project.scenes || [];
  for (const scene of scenes) {
    if (time >= scene.start && time < scene.end) return scene;
  }
  if (!scenes.length) return null;
  if (time < scenes[0].start) return scenes[0];
  return scenes[scenes.length - 1];
}

export function canvasPoint(canvas: HTMLCanvasElement, clientX: number, clientY: number): { x: number; y: number } {
  const rect = canvas.getBoundingClientRect();
  return {
    x: ((clientX - rect.left) / Math.max(1, rect.width)) * canvas.width,
    y: ((clientY - rect.top) / Math.max(1, rect.height)) * canvas.height,
  };
}

export function worldPoint(
  project: Project,
  time: number,
  screenX: number,
  screenY: number
): { x: number; y: number } {
  const width = project.width || 1280;
  const height = project.height || 720;
  const scene = sceneAt(project, time);
  const camera = scene?.camera || project.camera || { zoom: 1, panX: 0, panY: 0 };
  const zoom = camera.zoom || 1;
  const panX = camera.panX || 0;
  const panY = camera.panY || 0;
  return {
    x: (screenX - width / 2) / zoom + width / 2 - panX,
    y: (screenY - height / 2) / zoom + height / 2 - panY,
  };
}

export class ScenePreview {
  private cache: LayerCache = new Map();
  items: StageItem[] = [];

  async ensure(
    project: Project,
    characters: CharacterMeta[],
    backgrounds: BackgroundMeta[],
    props: PropMeta[] = []
  ): Promise<void> {
    const jobs: Promise<void>[] = [];
    for (const bg of backgrounds) jobs.push(this.remember(bg.path));
    for (const prop of props) jobs.push(this.remember(prop.path));
    for (const member of project.cast) {
      const character = characters.find((item) => item.id === member.characterId);
      if (!character) continue;
      const layers = character.layers as Record<string, any> | undefined;
      const files = new Set<string>(["preview.png", "body.png", "head.png"]);
      if (layers) {
        files.add(layers.body);
        files.add(layers.head);
        ["hairBack", "hair", "facial", "glasses", "headwear", "accessory"].forEach((key) => {
          if (layers[key]) files.add(String(layers[key]));
        });
        Object.values(layers.eyes || {}).forEach((name) => files.add(String(name)));
        Object.values(layers.brows || {}).forEach((name) => files.add(String(name)));
        Object.values(layers.mouth || {}).forEach((name) => files.add(String(name)));
        Object.values(layers.arms?.left || {}).forEach((name) => files.add(String(name)));
        Object.values(layers.arms?.right || {}).forEach((name) => files.add(String(name)));
      }
      if (member.heldProp?.id) {
        const held = props.find((item) => item.id === member.heldProp?.id);
        if (held) jobs.push(this.remember(held.path));
      }
      for (const file of files) {
        jobs.push(this.remember(`${character.folder}/${file}`));
      }
    }
    await Promise.all(jobs);
  }

  private async remember(path: string): Promise<void> {
    if (this.cache.has(path)) return;
    try {
      const img = await loadImage(api.fileUrl(path));
      this.cache.set(path, img);
    } catch {
      // missing optional layer
    }
  }

  hitTest(worldX: number, worldY: number): StageItem | null {
    const ordered = [...this.items].sort((a, b) => b.transform.z - a.transform.z);
    for (const item of ordered) {
      const { x, y, w, h } = item.box;
      if (worldX >= x && worldX <= x + w && worldY >= y && worldY <= y + h) return item;
    }
    return null;
  }

  hitHandle(worldX: number, worldY: number, selection: PreviewSelection | null, radius = 14): string | null {
    if (!selection) return null;
    const item = this.items.find((entry) => entry.kind === selection.kind && entry.id === selection.id);
    if (!item) return null;
    const corners = [
      ["nw", item.box.x, item.box.y],
      ["ne", item.box.x + item.box.w, item.box.y],
      ["sw", item.box.x, item.box.y + item.box.h],
      ["se", item.box.x + item.box.w, item.box.y + item.box.h],
    ] as const;
    for (const [name, x, y] of corners) {
      if (Math.hypot(worldX - x, worldY - y) <= radius) return name;
    }
    return null;
  }

  draw(
    canvas: HTMLCanvasElement,
    project: Project,
    characters: CharacterMeta[],
    backgrounds: BackgroundMeta[],
    time: number,
    playing: boolean,
    props: PropMeta[] = [],
    selection: PreviewSelection | null = null,
    guides: { x?: number | null; y?: number | null } = {}
  ): void {
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    const width = project.width || 1280;
    const height = project.height || 720;
    if (canvas.width !== width) canvas.width = width;
    if (canvas.height !== height) canvas.height = height;
    this.items = [];

    const scene = sceneAt(project, time);
    const bgId = scene?.background || project.background;
    const bg = backgrounds.find((item) => item.id === bgId) || backgrounds[0];
    const camera = scene?.camera || project.camera || { zoom: 1, panX: 0, panY: 0 };
    const zoom = camera.zoom || 1;
    const panX = camera.panX || 0;
    const panY = camera.panY || 0;

    ctx.save();
    ctx.translate(width / 2, height / 2);
    ctx.scale(zoom, zoom);
    ctx.translate(-width / 2 + panX, -height / 2 + panY);

    const bgImg = bg ? this.cache.get(bg.path) : undefined;
    const fit = scene?.backgroundFit || project.backgroundFit;
    if (bgImg) this.drawBackground(ctx, bgImg, width, height, fit);
    else {
      ctx.fillStyle = "#1b2430";
      ctx.fillRect(0, 0, width, height);
    }

    type DrawEntry = { z: number; draw: () => void };
    const entries: DrawEntry[] = [];
    const sceneProps = scene?.props || project.props || [];
    sceneProps.forEach((prop, index) => {
      const meta = props.find((item) => item.id === prop.id);
      const img = meta ? this.cache.get(meta.path) : undefined;
      if (!img) return;
      const transform = propTransformAt(project, prop, time, index);
      entries.push({
        z: transform.z,
        draw: () => this.drawProp(ctx, img, transform, width, height, prop.id),
      });
    });

    const tracks = new Map((project.timeline.tracks || []).map((track) => [track.characterId, track]));
    for (const member of project.cast) {
      const character = characters.find((item) => item.id === member.characterId);
      if (!character) continue;
      const track = tracks.get(member.characterId);
      const clip = activeClip(track, time);
      const events: { t: number; kind: "enter" | "exit" }[] = [];
      for (const item of track?.clips || []) {
        if (item.enter) events.push({ t: item.start, kind: "enter" });
        if (item.exit) events.push({ t: item.start + item.duration, kind: "exit" });
      }
      events.sort((a, b) => a.t - b.t);
      let visible = true;
      let enterAt: number | null = null;
      let exitAt: number | null = null;
      if (events.some((item) => item.kind === "enter")) visible = false;
      for (const event of events) {
        if (event.kind === "enter" && time >= event.t) {
          visible = true;
          enterAt = event.t;
        } else if (event.kind === "exit" && time >= event.t) {
          exitAt = event.t;
          visible = time < event.t + 0.4;
        }
      }

      const custom = hasCustomLayout(project, member);
      const transform = custom
        ? characterTransformAt(project, member, time)
        : {
            x: POSITION_X[clip?.position || member.position] ?? 0.5,
            y: 0.96,
            scale: member.scale || 1,
            flip: Boolean(member.flip),
            z: 10,
          };
      let xNorm = transform.x;
      if (!custom) {
        if (enterAt != null && time >= enterAt && time < enterAt + 0.45) {
          const startX = (POSITION_X[member.position] ?? 0.5) < 0.5 ? -0.2 : 1.2;
          xNorm = startX + (xNorm - startX) * ease((time - enterAt) / 0.45);
        }
        if (exitAt != null && time >= exitAt && time < exitAt + 0.4) {
          const endX = xNorm < 0.5 ? -0.25 : 1.25;
          xNorm = xNorm + (endX - xNorm) * ease((time - exitAt) / 0.4);
          visible = true;
        }
        if (clip?.action === "walk" && clip.position) {
          const prev = [...(track?.clips || [])].reverse().find((item) => item.start < clip.start && item.position);
          const from = POSITION_X[prev?.position || member.position] ?? 0.5;
          const to = POSITION_X[clip.position] ?? 0.5;
          xNorm = from + (to - from) * ease((time - clip.start) / Math.max(0.05, clip.duration));
        }
      } else {
        if (enterAt != null && time >= enterAt && time < enterAt + 0.45) {
          const startX = transform.x < 0.5 ? -0.2 : 1.2;
          xNorm = startX + (transform.x - startX) * ease((time - enterAt) / 0.45);
        }
        if (exitAt != null && time >= exitAt && time < exitAt + 0.4) {
          const endX = transform.x < 0.5 ? -0.25 : 1.25;
          xNorm = transform.x + (endX - transform.x) * ease((time - exitAt) / 0.4);
          visible = true;
        }
      }
      if (!visible) continue;

      const emotion = clip?.emotion || "neutral";
      const action = clip?.action && ["wave", "point", "think", "shrug"].includes(clip.action) ? clip.action : "idle";
      const speaking = Boolean(clip);
      const viseme = speaking && clip ? visemeAt(clip, time - clip.start) : "X";
      const cycle = (time + member.id.length) % 3.4;
      const eyes = cycle > 3.15 && cycle < 3.28 ? "closed" : cycle > 3.08 && cycle < 3.35 ? "half" : "open";
      let bob = Math.sin(time * 2.2) * 4 + (speaking ? Math.sin(time * 10) * 1.5 : 0);
      if (clip?.action === "nod") bob += Math.sin(time * 8) * 6;
      if (clip?.action === "walk") bob += Math.abs(Math.sin(time * 9)) * 5;

      entries.push({
        z: transform.z,
        draw: () =>
          this.drawCharacter(
            ctx,
            character,
            member.id,
            { ...transform, x: xNorm },
            width,
            height,
            bob,
            action,
            emotion,
            eyes,
            viseme,
            member.heldProp || null,
            props
          ),
      });
    }

    entries.sort((a, b) => a.z - b.z);
    for (const entry of entries) entry.draw();

    if (guides.x != null) {
      ctx.strokeStyle = "rgba(61, 214, 198, 0.9)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(width * guides.x, 0);
      ctx.lineTo(width * guides.x, height);
      ctx.stroke();
    }
    if (guides.y != null) {
      ctx.strokeStyle = "rgba(61, 214, 198, 0.9)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(0, height * guides.y);
      ctx.lineTo(width, height * guides.y);
      ctx.stroke();
    }

    if (selection) {
      const item = this.items.find((entry) => entry.kind === selection.kind && entry.id === selection.id);
      if (item) this.drawSelection(ctx, item);
    }
    ctx.restore();

    if (project.settings?.burnSubtitles !== false) {
      let subtitle = "";
      for (const track of project.timeline.tracks || []) {
        const clip = activeClip(track, time);
        if (clip?.text) subtitle = clip.text;
      }
      if (subtitle) {
        ctx.font = `${Math.max(18, Math.round(width / 42))}px Segoe UI, sans-serif`;
        const metrics = ctx.measureText(subtitle);
        const tw = metrics.width;
        const th = 28;
        const x = (width - tw) / 2;
        const y = height - 48;
        ctx.fillStyle = "rgba(0,0,0,0.62)";
        ctx.fillRect(x - 16, y - 22, tw + 32, th + 16);
        ctx.fillStyle = "#fff";
        ctx.fillText(subtitle, x, y);
      }
    }
  }

  private drawBackground(
    ctx: CanvasRenderingContext2D,
    img: HTMLImageElement,
    width: number,
    height: number,
    fit?: BackgroundFit
  ): void {
    const mode = fit?.mode || "fill";
    const zoom = fit?.zoom || 1;
    const offsetX = fit?.x || 0;
    const offsetY = fit?.y || 0;
    ctx.fillStyle = "#101218";
    ctx.fillRect(0, 0, width, height);
    let dw = width;
    let dh = height;
    if (mode !== "stretch") {
      const scaleX = width / img.width;
      const scaleY = height / img.height;
      const scale = (mode === "fill" ? Math.max(scaleX, scaleY) : Math.min(scaleX, scaleY)) * zoom;
      dw = img.width * scale;
      dh = img.height * scale;
    } else {
      dw = width * zoom;
      dh = height * zoom;
    }
    ctx.drawImage(img, (width - dw) / 2 + offsetX, (height - dh) / 2 + offsetY, dw, dh);
  }

  private drawProp(
    ctx: CanvasRenderingContext2D,
    img: HTMLImageElement,
    transform: StageTransform,
    width: number,
    height: number,
    id: string
  ): void {
    const pw = img.width * transform.scale;
    const ph = img.height * transform.scale;
    const x = width * transform.x - pw / 2;
    const y = height * transform.y;
    ctx.save();
    if (transform.flip) {
      ctx.translate(x + pw / 2, 0);
      ctx.scale(-1, 1);
      ctx.drawImage(img, -pw / 2, y, pw, ph);
    } else {
      ctx.drawImage(img, x, y, pw, ph);
    }
    ctx.restore();
    this.items.push({ kind: "prop", id, transform, box: { x, y, w: pw, h: ph } });
  }

  private drawCharacter(
    ctx: CanvasRenderingContext2D,
    character: CharacterMeta,
    memberId: string,
    transform: StageTransform,
    width: number,
    height: number,
    bob: number,
    action: string,
    emotion: string,
    eyes: string,
    viseme: string,
    heldProp: { id: string; hand: "left" | "right" } | null = null,
    props: PropMeta[] = []
  ): void {
    const layers = (character.layers || {}) as Record<string, any>;
    const files = [
      character.hairMode === "back" ? layers.hairBack || "hair_back.png" : "",
      layers.arms?.left?.[action] || "arm_l_idle.png",
      layers.arms?.right?.[action] || "arm_r_idle.png",
      layers.body || "body.png",
      layers.head || "head.png",
      layers.eyes?.[eyes] || "eyes_open.png",
      layers.brows?.[emotion] || "brows_neutral.png",
      layers.mouth?.[viseme] || "mouth_X.png",
      layers.facial || "",
      layers.hair || "",
      layers.glasses || "",
      layers.headwear || "",
      layers.accessory || "",
    ].filter(Boolean);
    const spriteH = height * 0.78 * (transform.scale || 1);
    const first = this.cache.get(`${character.folder}/${files[2]}`);
    const ratio = first ? spriteH / first.height : 1;
    const spriteW = first ? first.width * ratio : spriteH * 0.58;
    const cx = width * transform.x;
    const feet = height * transform.y + bob;
    const x = cx - spriteW / 2;
    const y = feet - spriteH;
    ctx.save();
    if (transform.flip) {
      ctx.translate(cx, 0);
      ctx.scale(-1, 1);
      ctx.translate(-cx, 0);
    }
    for (const file of files) {
      const img = this.cache.get(`${character.folder}/${file}`);
      if (img) ctx.drawImage(img, x, y, spriteW, spriteH);
    }
    if (heldProp?.id) {
      const meta = props.find((item) => item.id === heldProp.id);
      const img = meta ? this.cache.get(meta.path) : undefined;
      if (img) {
        const anchors = character.hands?.[action] || { left: [92, 436], right: [328, 436] };
        const hand = heldProp.hand === "left" ? anchors.left : anchors.right;
        const scale = spriteW / 420;
        const pw = 120 * scale;
        const ph = 120 * scale;
        ctx.drawImage(img, x + hand[0] * scale - pw / 2, y + hand[1] * scale - ph * 0.6, pw, ph);
      }
    }
    ctx.restore();
    this.items.push({
      kind: "character",
      id: memberId,
      transform,
      box: { x, y, w: spriteW, h: spriteH },
    });
  }

  private drawSelection(ctx: CanvasRenderingContext2D, item: StageItem): void {
    const { x, y, w, h } = item.box;
    ctx.save();
    ctx.strokeStyle = "#3dd6c6";
    ctx.lineWidth = 2;
    ctx.setLineDash([6, 4]);
    ctx.strokeRect(x - 4, y - 4, w + 8, h + 8);
    ctx.setLineDash([]);
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = "#1b2430";
    for (const [hx, hy] of [
      [x - 4, y - 4],
      [x + w + 4, y - 4],
      [x - 4, y + h + 4],
      [x + w + 4, y + h + 4],
    ]) {
      ctx.beginPath();
      ctx.rect(hx - 5, hy - 5, 10, 10);
      ctx.fill();
      ctx.stroke();
    }
    ctx.restore();
  }
}
