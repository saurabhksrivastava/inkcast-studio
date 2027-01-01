export function sceneBlocks(script: string): { title: string; startLine: number; text: string }[] {
  const lines = script.split("\n");
  const blocks: { title: string; startLine: number; text: string }[] = [];
  let current: string[] = [];
  let title = "Scene 1";
  let startLine = 0;
  const flush = () => {
    if (!current.length) return;
    blocks.push({ title, startLine, text: current.join("\n") });
  };
  lines.forEach((line, index) => {
    if (line.trim().toLowerCase().startsWith("# scene:")) {
      flush();
      current = [line];
      title = line.split(":").slice(1).join(":").trim() || `Scene ${blocks.length + 1}`;
      startLine = index;
    } else {
      current.push(line);
    }
  });
  flush();
  return blocks.length ? blocks : [{ title: "Scene 1", startLine: 0, text: script }];
}

export function replaceSceneDirective(script: string, sceneIndex: number, directive: string, value: string): string {
  const blocks = sceneBlocks(script);
  const block = blocks[sceneIndex];
  if (!block) return script;
  const lines = block.text.split("\n");
  const prefix = `@${directive}`;
  let replaced = false;
  const next = lines.map((line) => {
    if (line.trim().toLowerCase().startsWith(prefix)) {
      replaced = true;
      return `${prefix} ${value}`.trim();
    }
    return line;
  });
  if (!replaced) {
    const insertAt = next.findIndex((line) => line.trim().toLowerCase().startsWith("# scene:"));
    next.splice(insertAt >= 0 ? insertAt + 1 : 0, 0, `${prefix} ${value}`.trim());
  }
  blocks[sceneIndex] = { ...block, text: next.join("\n") };
  return blocks.map((item) => item.text).join("\n");
}

export function addScene(script: string, title = "New scene"): string {
  const trimmed = script.trimEnd();
  return `${trimmed}\n\n# Scene: ${title}\n@bg studio\n@camera zoom 1.0 pan 0 0\n\nMIRA: A new scene begins.\n`;
}

export function patchClipInScript(
  script: string,
  clipText: string,
  updates: { emotion?: string; action?: string; voice?: string; engine?: string; speed?: number; pitch?: number }
): string {
  const lines = script.split("\n");
  const index = lines.findIndex((line) => line.includes(":") && line.includes(clipText.slice(0, 24)));
  if (index < 0) return script;
  const raw = lines[index];
  const match = raw.match(/^(\s*[A-Za-z][A-Za-z0-9_\- ]{0,40}\s*)((?:\[[^\]]+\]\s*)*)(:\s*.*)$/);
  if (!match) return script;
  const tags = (match[2].match(/\[[^\]]+\]/g) || []).map((tag) => tag.slice(1, -1));
  const keep = tags.filter((tag) => {
    const lower = tag.toLowerCase();
    if (updates.emotion && ["neutral", "happy", "angry", "sad", "surprised"].includes(lower)) return false;
    if (updates.action && ["idle", "wave", "point", "think", "shrug", "nod"].includes(lower)) return false;
    if (updates.voice && lower.startsWith("voice:")) return false;
    if (updates.engine && lower.startsWith("engine:")) return false;
    if (updates.speed != null && lower.startsWith("speed:")) return false;
    if (updates.pitch != null && lower.startsWith("pitch:")) return false;
    return true;
  });
  if (updates.emotion) keep.push(updates.emotion);
  if (updates.action && updates.action !== "idle") keep.push(updates.action);
  if (updates.voice) keep.push(`voice:${updates.voice}`);
  if (updates.engine) keep.push(`engine:${updates.engine}`);
  if (updates.speed != null) keep.push(`speed:${updates.speed}`);
  if (updates.pitch != null) keep.push(`pitch:${updates.pitch}`);
  const tagText = keep.length ? ` ${keep.map((tag) => `[${tag}]`).join(" ")} ` : " ";
  lines[index] = `${match[1].trimEnd()}${tagText}${match[3]}`;
  return lines.join("\n");
}
