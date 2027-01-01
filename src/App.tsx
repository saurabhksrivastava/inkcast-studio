import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { api, waitForJob } from "./api";
import CharacterBuilder from "./CharacterBuilder";
import { fileToBase64 } from "./builderRaster";
import { canvasPoint, ScenePreview, worldPoint, type PreviewSelection } from "./previewCanvas";
import {
  characterTransformAt,
  clipAtTime,
  defaultCharacterTransform,
  ensureSceneLayout,
  propTransformAt,
  snapValue,
  writeStageTransform,
  type StageTransform,
} from "./stageLayout";
import { addScene, patchClipInScript, replaceSceneDirective, sceneBlocks } from "./scriptUtils";
import type {
  AppSettings,
  AudioAsset,
  BackgroundMeta,
  CastMember,
  CharacterMeta,
  Clip,
  EngineStatus,
  Project,
  PropMeta,
  SetupStatus,
  TemplateMeta,
  Track,
  UpdateEvent,
} from "./types";

const SHORTCUTS = "Space play · Drag preview to stage · Arrows nudge · Ctrl+S save · Ctrl+Z undo · Ctrl+Y redo · Ctrl+Enter generate · Ctrl+E export · Ctrl+, settings";

function clone<T>(value: T): T {
  return JSON.parse(JSON.stringify(value));
}

function applySceneBackground(draft: Project, sceneIndex: number, backgroundId: string) {
  draft.background = backgroundId;
  draft.script = replaceSceneDirective(draft.script, sceneIndex, "bg", backgroundId);
  const scenes = draft.timeline.scenes || draft.scenes || [];
  if (scenes[sceneIndex]) scenes[sceneIndex].background = backgroundId;
  if (draft.scenes?.[sceneIndex]) draft.scenes[sceneIndex].background = backgroundId;
}

function applySceneFit(draft: Project, sceneIndex: number, fit: NonNullable<Project["backgroundFit"]>) {
  const scenes = draft.timeline.scenes || draft.scenes || [];
  if (scenes[sceneIndex]) scenes[sceneIndex].backgroundFit = fit;
  if (draft.scenes?.[sceneIndex]) draft.scenes[sceneIndex].backgroundFit = fit;
}

export default function App() {
  const [project, setProject] = useState<Project | null>(null);
  const [characters, setCharacters] = useState<CharacterMeta[]>([]);
  const [backgrounds, setBackgrounds] = useState<BackgroundMeta[]>([]);
  const [props, setProps] = useState<PropMeta[]>([]);
  const [music, setMusic] = useState<AudioAsset[]>([]);
  const [sfx, setSfx] = useState<AudioAsset[]>([]);
  const [templates, setTemplates] = useState<TemplateMeta[]>([]);
  const [engines, setEngines] = useState<EngineStatus[]>([]);
  const [setup, setSetup] = useState<SetupStatus | null>(null);
  const [settings, setSettings] = useState<AppSettings | null>(null);
  const [showWizard, setShowWizard] = useState(false);
  const [showExport, setShowExport] = useState(false);
  const [showEditor, setShowEditor] = useState(false);
  const [showBuilder, setShowBuilder] = useState(false);
  const [propQuery, setPropQuery] = useState("");
  const [propCategory, setPropCategory] = useState("all");
  const [showSettings, setShowSettings] = useState(false);
  const [recoveryName, setRecoveryName] = useState<string | null>(null);
  const [appVersion, setAppVersion] = useState("1.1.0");
  const [updateOpen, setUpdateOpen] = useState(false);
  const [updateManual, setUpdateManual] = useState(false);
  const [updateVersion, setUpdateVersion] = useState("");
  const [updateNotes, setUpdateNotes] = useState("");
  const [updateStatus, setUpdateStatus] = useState("");
  const [updatePercent, setUpdatePercent] = useState(0);
  const [updateReady, setUpdateReady] = useState(false);
  const [updateBusy, setUpdateBusy] = useState(false);
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState("Ready");
  const [progress, setProgress] = useState(0);
  const [time, setTime] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [selectedClip, setSelectedClip] = useState<string | null>(null);
  const [selectedChar, setSelectedChar] = useState<string>("mira");
  const [selectedScene, setSelectedScene] = useState(0);
  const [selection, setSelection] = useState<PreviewSelection | null>(null);
  const [guides, setGuides] = useState<{ x?: number | null; y?: number | null }>({});
  const dragRef = useRef<{
    mode: "move" | "scale";
    kind: "character" | "prop";
    id: string;
    origin: StageTransform;
    startX: number;
    startY: number;
  } | null>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const previewer = useRef(new ScenePreview());
  const history = useRef<Project[]>([]);
  const future = useRef<Project[]>([]);
  const audioRef = useRef<HTMLAudioElement | null>(null);
  const musicRef = useRef<HTMLAudioElement | null>(null);
  const sfxRef = useRef<HTMLAudioElement | null>(null);
  const playStart = useRef<number>(0);
  const playOrigin = useRef<number>(0);

  const scenes = useMemo(() => (project ? sceneBlocks(project.script) : []), [project]);
  const timelineScenes = project?.timeline.scenes || project?.scenes || [];

  const pushHistory = useCallback((current: Project) => {
    history.current.push(clone(current));
    if (history.current.length > 80) history.current.shift();
    future.current = [];
  }, []);

  const updateProject = useCallback(
    (updater: (draft: Project) => Project, record = true) => {
      setProject((current) => {
        if (!current) return current;
        if (record) pushHistory(current);
        return updater(clone(current));
      });
    },
    [pushHistory]
  );

  const refreshLibrary = useCallback(async () => {
    const lib = await api.library();
    setCharacters(lib.characters);
    setBackgrounds(lib.backgrounds);
    setProps(lib.props || []);
    setMusic(lib.audio?.music || []);
    setSfx(lib.audio?.sfx || []);
    setTemplates(lib.templates || []);
    setEngines(lib.engines);
  }, []);

  useEffect(() => {
    (async () => {
      try {
        await api.health();
        const [proj, st, appSettings, recovery] = await Promise.all([
          api.getProject(),
          api.setupStatus(),
          api.getSettings(),
          api.recovery(),
        ]);
        setProject(proj);
        setSetup(st);
        setSettings(appSettings);
        await refreshLibrary();
        if (!st.offlineReady || !st.kokoro || !st.rhubarb || !st.ffmpeg || !st.espeak) setShowWizard(true);
        if (recovery.available) setRecoveryName(recovery.name || "Untitled Cartoon");
        setStatus("Studio ready");
      } catch (err) {
        setStatus(`Backend unavailable: ${String(err)}`);
      }
    })();
  }, [refreshLibrary]);

  useEffect(() => {
    const bridge = window.inkcast;
    if (!bridge?.onUpdateEvent) return;
    bridge.getAppVersion?.().then(setAppVersion).catch(() => undefined);
    const stopEvents = bridge.onUpdateEvent((event: UpdateEvent) => {
      if (event.type === "checking") {
        setUpdateManual(event.manual);
        if (event.manual) {
          setUpdateOpen(true);
          setUpdateStatus("Checking GitHub Releases…");
          setUpdateBusy(true);
        }
        return;
      }
      if (event.type === "available") {
        setUpdateManual(event.manual);
        setUpdateVersion(event.version);
        setUpdateNotes(event.notes);
        setUpdateReady(false);
        setUpdatePercent(0);
        setUpdateBusy(false);
        setUpdateStatus(`Current version ${event.currentVersion}`);
        setUpdateOpen(true);
        return;
      }
      if (event.type === "not-available") {
        setUpdateBusy(false);
        if (event.manual) {
          setUpdateVersion("");
          setUpdateNotes("");
          setUpdateReady(false);
          setUpdateStatus(`InkCast Studio ${event.version} is up to date.`);
          setUpdateOpen(true);
        }
        return;
      }
      if (event.type === "progress") {
        setUpdateOpen(true);
        setUpdateBusy(true);
        setUpdatePercent(event.percent);
        setUpdateStatus(`Downloading update… ${Math.round(event.percent)}%`);
        return;
      }
      if (event.type === "downloaded") {
        setUpdateOpen(true);
        setUpdateBusy(false);
        setUpdateReady(true);
        setUpdatePercent(100);
        setUpdateVersion(event.version);
        setUpdateStatus("Download complete. Restart to install the update.");
        return;
      }
      if (event.type === "error" || event.type === "disabled") {
        setUpdateBusy(false);
        if (event.manual) {
          setUpdateStatus(event.message);
          setUpdateOpen(true);
        }
      }
    });
    const stopMenu = bridge.onMenuCheckUpdates?.(() => {
      setUpdateManual(true);
      void bridge.checkForUpdates(true);
    });
    void bridge.checkForUpdates(false);
    return () => {
      stopEvents();
      stopMenu?.();
    };
  }, []);

  useEffect(() => {
    if (!project) return;
    const delay = Math.max(1000, (settings?.autosaveSeconds || 4) * 1000);
    const handle = window.setTimeout(() => {
      api.autosave(project).catch(() => undefined);
    }, delay);
    return () => window.clearTimeout(handle);
  }, [project, settings]);

  useEffect(() => {
    if (!project) return;
    let cancelled = false;
    previewer.current.ensure(project, characters, backgrounds, props).then(() => {
      if (cancelled || !canvasRef.current) return;
      previewer.current.draw(canvasRef.current, project, characters, backgrounds, time, playing, props, selection, guides);
    });
    return () => {
      cancelled = true;
    };
  }, [project, characters, backgrounds, props, time, playing, selection, guides]);

  useEffect(() => {
    if (!playing) return;
    let raf = 0;
    const tick = () => {
      const elapsed = (performance.now() - playStart.current) / 1000;
      const next = playOrigin.current + elapsed;
      const duration = project?.timeline.duration || 0;
      if (next >= duration) {
        setTime(duration);
        setPlaying(false);
        return;
      }
      setTime(next);
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [playing, project]);

  const playClipAudio = useCallback(
    (t: number) => {
      if (!project) return;
      let speaking = false;
      for (const track of project.timeline.tracks) {
        for (const clip of track.clips) {
          if (clip.audio && t >= clip.start && t < clip.start + clip.duration) {
            const audio = audioRef.current;
            if (audio && audio.dataset.clip !== clip.id) {
              audio.src = api.fileUrl(clip.audio);
              audio.dataset.clip = clip.id;
              audio.currentTime = Math.max(0, t - clip.start);
              audio.play().catch(() => undefined);
            }
            speaking = true;
            break;
          }
        }
      }
      if (!speaking) audioRef.current?.pause();

      const musicClip = (project.timeline.audio || []).find(
        (clip) => clip.kind === "music" && t >= clip.start && t < clip.start + clip.duration
      );
      const musicEl = musicRef.current;
      if (musicEl) {
        if (musicClip) {
          if (musicEl.dataset.clip !== musicClip.id) {
            musicEl.src = api.fileUrl(musicClip.audio);
            musicEl.dataset.clip = musicClip.id;
            musicEl.loop = true;
          }
          musicEl.volume = Math.max(0, Math.min(1, musicClip.volume ?? 0.22));
          const local = (t - musicClip.start) % Math.max(0.2, musicEl.duration || musicClip.duration);
          if (Math.abs((musicEl.currentTime || 0) - local) > 0.35) musicEl.currentTime = local;
          musicEl.play().catch(() => undefined);
        } else {
          musicEl.pause();
        }
      }

      const sfxClip = (project.timeline.audio || []).find(
        (clip) => clip.kind === "sfx" && t >= clip.start && t < clip.start + clip.duration
      );
      const sfxEl = sfxRef.current;
      if (sfxEl) {
        if (sfxClip) {
          if (sfxEl.dataset.clip !== sfxClip.id) {
            sfxEl.src = api.fileUrl(sfxClip.audio);
            sfxEl.dataset.clip = sfxClip.id;
            sfxEl.volume = Math.max(0, Math.min(1, sfxClip.volume ?? 0.7));
            sfxEl.currentTime = Math.max(0, t - sfxClip.start);
            sfxEl.play().catch(() => undefined);
          }
        } else if (!sfxEl.paused && sfxEl.dataset.clip) {
          sfxEl.pause();
          sfxEl.dataset.clip = "";
        }
      }
    },
    [project]
  );

  useEffect(() => {
    if (playing) playClipAudio(time);
    else {
      audioRef.current?.pause();
      musicRef.current?.pause();
      sfxRef.current?.pause();
    }
  }, [playing, time, playClipAudio]);

  const undo = () => {
    if (!project || history.current.length === 0) return;
    future.current.push(clone(project));
    setProject(history.current.pop()!);
  };
  const redo = () => {
    if (!project || future.current.length === 0) return;
    history.current.push(clone(project));
    setProject(future.current.pop()!);
  };

  const runJob = async (jobId: string) => {
    setBusy(true);
    const job = await waitForJob(jobId, (j) => {
      setStatus(j.message);
      setProgress(j.progress);
    });
    setBusy(false);
    setProgress(job.status === "done" ? 1 : 0);
    if (job.status === "error") {
      setStatus(job.message);
      throw new Error(job.message);
    }
    return job;
  };

  const generate = async () => {
    if (!project) return;
    setStatus("Generating voices and lip sync…");
    const { jobId } = await api.generate(project);
    const job = await runJob(jobId);
    setProject(job.result as Project);
    setTime(0);
  };

  const save = async () => {
    if (!project) return;
    const path = window.inkcast ? await window.inkcast.saveProject() : undefined;
    const result = await api.saveProject(project, path || undefined);
    setStatus(`Saved ${result.path}`);
  };

  const load = async () => {
    const path = window.inkcast ? await window.inkcast.openProject() : prompt("Project JSON path");
    if (!path) return;
    const loaded = await api.loadProject(path);
    setProject(loaded);
    setStatus(`Loaded ${path}`);
  };

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      const meta = event.ctrlKey || event.metaKey;
      if (event.code === "Space" && !(event.target instanceof HTMLTextAreaElement) && !(event.target instanceof HTMLInputElement)) {
        event.preventDefault();
        setPlaying((p) => {
          if (!p) {
            playStart.current = performance.now();
            playOrigin.current = time;
          }
          return !p;
        });
      }
      if (meta && event.key.toLowerCase() === "s") {
        event.preventDefault();
        save();
      }
      if (meta && event.key.toLowerCase() === "z") {
        event.preventDefault();
        undo();
      }
      if (meta && event.key.toLowerCase() === "y") {
        event.preventDefault();
        redo();
      }
      if (meta && event.key === "Enter") {
        event.preventDefault();
        generate();
      }
      if (meta && event.key.toLowerCase() === "e") {
        event.preventDefault();
        setShowExport(true);
      }
      if (meta && event.key === ",") {
        event.preventDefault();
        setShowSettings(true);
      }
      if (
        selection &&
        project &&
        ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(event.key) &&
        !(event.target instanceof HTMLTextAreaElement) &&
        !(event.target instanceof HTMLInputElement)
      ) {
        event.preventDefault();
        const step = event.shiftKey ? 0.02 : 0.006;
        const dx = event.key === "ArrowLeft" ? -step : event.key === "ArrowRight" ? step : 0;
        const dy = event.key === "ArrowUp" ? -step : event.key === "ArrowDown" ? step : 0;
        updateProject((draft) => {
          const current = currentTransform(draft, selection, time);
          writeStageTransform(
            draft,
            selection.kind,
            selection.id,
            time,
            { ...current, x: current.x + dx, y: current.y + dy },
            Boolean(clipAtTime(draft, time))
          );
          return draft;
        });
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  const selectedLine = useMemo(() => {
    if (!project || !selectedClip) return null;
    for (const track of project.timeline.tracks) {
      const clip = track.clips.find((c) => c.id === selectedClip);
      if (clip) return { track, clip };
    }
    for (const clip of project.timeline.audio || []) {
      if (clip.id === selectedClip) return { audio: clip };
    }
    return null;
  }, [project, selectedClip]);

  if (!project) {
    return <div className="app"><div className="statusbar">{status}</div></div>;
  }

  const currentScene = timelineScenes[selectedScene];

  const currentTransform = (draft: Project, item: PreviewSelection, at: number): StageTransform => {
    if (item.kind === "prop") {
      const scene = (draft.timeline.scenes || draft.scenes || [])[selectedScene];
      const propsOnScene = scene?.props || draft.props || [];
      const prop = propsOnScene.find((entry) => entry.id === item.id) || { id: item.id, position: "center" };
      return propTransformAt(draft, prop, at);
    }
    const member = draft.cast.find((entry) => entry.id === item.id) || draft.cast[0];
    return characterTransformAt(draft, member, at);
  };

  const applySelectionPatch = (patch: Partial<StageTransform>, record = true) => {
    if (!selection) return;
    updateProject((draft) => {
      const current = currentTransform(draft, selection, time);
      writeStageTransform(draft, selection.kind, selection.id, time, { ...current, ...patch }, Boolean(clipAtTime(draft, time)));
      return draft;
    }, record);
  };

  return (
    <div className="app">
      <audio ref={audioRef} />
      <audio ref={musicRef} />
      <audio ref={sfxRef} />
      <div className="chrome">
      <header className="topbar">
        <div className="brand">INK<span>CAST</span> STUDIO</div>
        <button className="btn" onClick={() => api.newProject().then(setProject)}>New</button>
        <button className="btn" onClick={load}>Open</button>
        <button className="btn" onClick={save}>Save</button>
        <button className="btn" onClick={undo}>Undo</button>
        <button className="btn" onClick={redo}>Redo</button>
        <div className="spacer" />
        <button className="btn" onClick={() => setShowWizard(true)}>Setup</button>
        <button className="btn" onClick={() => setShowSettings(true)}>Settings</button>
        <button className="btn" onClick={() => setShowBuilder(true)}>Character builder</button>
        <button className="btn" onClick={() => setShowEditor(true)}>Character editor</button>
        <button className="btn primary" disabled={busy} onClick={generate}>Generate voices</button>
        <button className="btn primary" disabled={busy} onClick={() => setShowExport(true)}>Export</button>
      </header>

      {recoveryName && (
        <div className="banner">
          Unsaved work from {recoveryName} was recovered after the last session.
          <button className="btn primary" onClick={async () => { setProject(await api.restoreRecovery()); setRecoveryName(null); }}>Restore</button>
          <button className="btn" onClick={async () => { await api.discardRecovery(); setRecoveryName(null); }}>Discard</button>
        </div>
      )}
      </div>

      <div className="workspace">
        <aside className="panel">
          <h2>Templates</h2>
          <div className="section">
            <select
              defaultValue=""
              onChange={async (e) => {
                if (!e.target.value) return;
                const next = await api.applyTemplate(e.target.value);
                pushHistory(project);
                setProject(next);
                e.target.value = "";
              }}
            >
              <option value="">Load example story…</option>
              {templates.map((item) => (
                <option key={item.id} value={item.id}>{item.name}</option>
              ))}
            </select>
          </div>
          <h2>Scenes</h2>
          <div className="section">
            {scenes.map((scene, index) => (
              <button
                key={`${scene.title}-${index}`}
                className={`scene-item ${selectedScene === index ? "active" : ""}`}
                onClick={() => {
                  setSelectedScene(index);
                  const span = timelineScenes[index];
                  if (span) setTime(span.start);
                }}
              >
                <strong>{scene.title}</strong>
                <span className="muted">{timelineScenes[index] ? `${timelineScenes[index].start.toFixed(1)}s` : "not generated"}</span>
              </button>
            ))}
            <button className="btn" onClick={() => updateProject((draft) => ({ ...draft, script: addScene(draft.script) }))}>Add scene</button>
          </div>
          <h2>Characters</h2>
          <div className="section">
            <button className="btn primary" onClick={() => setShowBuilder(true)}>Build a character</button>
          </div>
          <div className="section char-grid">
            {characters.map((ch) => (
              <button
                key={ch.id}
                className={`char-card ${selectedChar === ch.id ? "active" : ""}`}
                draggable
                onDragStart={(event) => {
                  event.dataTransfer.setData("application/x-inkcast-character", ch.id);
                  event.dataTransfer.effectAllowed = "copy";
                }}
                onClick={() => setSelectedChar(ch.id)}
              >
                <img src={api.fileUrl(ch.preview)} alt={ch.name} />
                <div>{ch.name}</div>
              </button>
            ))}
          </div>
          <div className="section">
            <button
              className="btn"
              onClick={() => {
                const ch = characters.find((c) => c.id === selectedChar);
                if (!ch) return;
                updateProject((draft) => {
                  if (draft.cast.some((m) => m.characterId === ch.id)) return draft;
                  const member: CastMember = {
                    id: ch.id,
                    characterId: ch.id,
                    name: ch.name.toUpperCase(),
                    voice: ch.defaultVoice || "af_heart",
                    engine: draft.settings.defaultEngine,
                    position: draft.cast.length % 2 === 0 ? "left" : "right",
                    scale: 1,
                  };
                  draft.cast.push(member);
                  return draft;
                });
              }}
            >
              Add to scene
            </button>
          </div>
          <h2>Cast and voices</h2>
          <div className="section">
            {project.cast.map((member, index) => (
              <div className="card" key={member.id}>
                <strong>{member.name}</strong>
                <label className="field">
                  Engine
                  <select
                    value={member.engine}
                    onChange={(e) =>
                      updateProject((draft) => {
                        draft.cast[index].engine = e.target.value;
                        return draft;
                      })
                    }
                  >
                    {engines.map((engine) => (
                      <option key={engine.id} value={engine.id} disabled={!engine.available}>
                        {engine.name} {engine.available ? "" : "(missing)"}
                      </option>
                    ))}
                  </select>
                </label>
                <label className="field">
                  Voice
                  <select
                    value={member.voice}
                    onChange={(e) =>
                      updateProject((draft) => {
                        draft.cast[index].voice = e.target.value;
                        return draft;
                      })
                    }
                  >
                    {(engines.find((e) => e.id === member.engine)?.voices || []).map((voice) => (
                      <option key={voice.id} value={voice.id}>{voice.name}</option>
                    ))}
                  </select>
                </label>
                <label className="field">
                  Position
                  <select
                    value={member.position}
                    onChange={(e) =>
                      updateProject((draft) => {
                        draft.cast[index].position = e.target.value;
                        return draft;
                      })
                    }
                  >
                    <option value="left">Left</option>
                    <option value="center">Center</option>
                    <option value="right">Right</option>
                  </select>
                </label>
                <label className="field">
                  Hold prop
                  <select
                    value={member.heldProp?.id || ""}
                    onChange={(e) =>
                      updateProject((draft) => {
                        draft.cast[index].heldProp = e.target.value
                          ? { id: e.target.value, hand: draft.cast[index].heldProp?.hand || "right" }
                          : null;
                        return draft;
                      })
                    }
                  >
                    <option value="">None</option>
                    {props.map((prop) => (
                      <option key={prop.id} value={prop.id}>{prop.name}</option>
                    ))}
                  </select>
                </label>
                {member.heldProp?.id ? (
                  <label className="field">
                    Hand
                    <select
                      value={member.heldProp.hand}
                      onChange={(e) =>
                        updateProject((draft) => {
                          if (draft.cast[index].heldProp) draft.cast[index].heldProp!.hand = e.target.value as "left" | "right";
                          return draft;
                        })
                      }
                    >
                      <option value="right">Right</option>
                      <option value="left">Left</option>
                    </select>
                  </label>
                ) : null}
                <label className="field">
                  Scale
                  <input
                    type="range"
                    min={0.6}
                    max={1.4}
                    step={0.02}
                    value={member.scale}
                    onChange={(e) =>
                      updateProject((draft) => {
                        draft.cast[index].scale = Number(e.target.value);
                        return draft;
                      })
                    }
                  />
                </label>
                <button
                  className="btn"
                  onClick={() =>
                    updateProject((draft) => {
                      draft.cast = draft.cast.filter((item) => item.id !== member.id);
                      return draft;
                    })
                  }
                >
                  Remove
                </button>
              </div>
            ))}
          </div>
          <h2>Backgrounds</h2>
          <div className="section">
            <label className="btn file-btn">
              Import background
              <input
                type="file"
                accept="image/png,image/jpeg,image/webp"
                hidden
                onChange={async (event) => {
                  const file = event.target.files?.[0];
                  event.target.value = "";
                  if (!file) return;
                  const data = await fileToBase64(file);
                  const item = await api.importMedia("background", file.name, data, file.name, project.id) as BackgroundMeta;
                  await refreshLibrary();
                  updateProject((draft) => {
                    applySceneBackground(draft, selectedScene, item.id);
                    return draft;
                  });
                  setStatus(`Imported background ${item.name}`);
                }}
              />
            </label>
          </div>
          <div className="section bg-grid">
            {backgrounds.map((bg) => (
              <button
                key={bg.id}
                className={`bg-card ${(currentScene?.background || project.background) === bg.id ? "active" : ""}`}
                onClick={() =>
                  updateProject((draft) => {
                    applySceneBackground(draft, selectedScene, bg.id);
                    return draft;
                  })
                }
              >
                <img src={api.fileUrl(bg.path)} alt={bg.name} />
                <div>{bg.name}{bg.custom ? " · custom" : ""}</div>
              </button>
            ))}
          </div>
          <div className="section">
            <label className="field">Background fit
              <select
                value={project.backgroundFit?.mode || "fill"}
                onChange={(e) =>
                  updateProject((draft) => {
                    draft.backgroundFit = { mode: e.target.value as "fit" | "fill" | "stretch", x: draft.backgroundFit?.x || 0, y: draft.backgroundFit?.y || 0, zoom: draft.backgroundFit?.zoom || 1 };
                    applySceneFit(draft, selectedScene, draft.backgroundFit);
                    return draft;
                  })
                }
              >
                <option value="fill">Fill</option>
                <option value="fit">Fit</option>
                <option value="stretch">Stretch</option>
              </select>
            </label>
            <label className="field">Background zoom
              <input
                type="range"
                min={0.4}
                max={2.5}
                step={0.02}
                value={project.backgroundFit?.zoom || 1}
                onChange={(e) =>
                  updateProject((draft) => {
                    draft.backgroundFit = { mode: draft.backgroundFit?.mode || "fill", x: draft.backgroundFit?.x || 0, y: draft.backgroundFit?.y || 0, zoom: Number(e.target.value) };
                    applySceneFit(draft, selectedScene, draft.backgroundFit);
                    return draft;
                  })
                }
              />
            </label>
            <label className="field">Background X
              <input
                type="range"
                min={-400}
                max={400}
                step={2}
                value={project.backgroundFit?.x || 0}
                onChange={(e) =>
                  updateProject((draft) => {
                    draft.backgroundFit = { mode: draft.backgroundFit?.mode || "fill", x: Number(e.target.value), y: draft.backgroundFit?.y || 0, zoom: draft.backgroundFit?.zoom || 1 };
                    applySceneFit(draft, selectedScene, draft.backgroundFit);
                    return draft;
                  })
                }
              />
            </label>
            <label className="field">Background Y
              <input
                type="range"
                min={-240}
                max={240}
                step={2}
                value={project.backgroundFit?.y || 0}
                onChange={(e) =>
                  updateProject((draft) => {
                    draft.backgroundFit = { mode: draft.backgroundFit?.mode || "fill", x: draft.backgroundFit?.x || 0, y: Number(e.target.value), zoom: draft.backgroundFit?.zoom || 1 };
                    applySceneFit(draft, selectedScene, draft.backgroundFit);
                    return draft;
                  })
                }
              />
            </label>
          </div>
          <h2>Props</h2>
          <div className="section">
            <input
              placeholder="Search props"
              value={propQuery}
              onChange={(e) => setPropQuery(e.target.value)}
              style={{ width: "100%", marginBottom: 8 }}
            />
            <div className="chip-row">
              {["all", ...Array.from(new Set(props.map((item) => item.category || "everyday")))].map((category) => (
                <button key={category} className={`btn ${propCategory === category ? "primary" : ""}`} onClick={() => setPropCategory(category)}>
                  {category}
                </button>
              ))}
            </div>
            <label className="btn file-btn" style={{ marginTop: 8 }}>
              Import prop image
              <input
                type="file"
                accept="image/png,image/jpeg,image/webp"
                hidden
                onChange={async (event) => {
                  const file = event.target.files?.[0];
                  event.target.value = "";
                  if (!file) return;
                  const data = await fileToBase64(file);
                  await api.importMedia("prop", file.name, data, file.name, project.id);
                  await refreshLibrary();
                  setStatus(`Imported prop ${file.name}`);
                }}
              />
            </label>
            <div className="prop-grid">
              {props
                .filter((prop) => (propCategory === "all" || (prop.category || "everyday") === propCategory))
                .filter((prop) => prop.name.toLowerCase().includes(propQuery.toLowerCase()) || prop.id.includes(propQuery.toLowerCase()))
                .map((prop) => (
                  <button
                    key={prop.id}
                    className="prop-card"
                    draggable
                    title={prop.name}
                    onDragStart={(event) => {
                      event.dataTransfer.setData("application/x-inkcast-prop", prop.id);
                      event.dataTransfer.effectAllowed = "copy";
                    }}
                    onClick={() =>
                      updateProject((draft) => {
                        const block = sceneBlocks(draft.script)[selectedScene];
                        if (block && !block.text.includes(`@prop ${prop.id}`)) {
                          draft.script = `${draft.script.trimEnd()}\n`;
                          const blocks = sceneBlocks(draft.script);
                          blocks[selectedScene].text = `${blocks[selectedScene].text.trimEnd()}\n@prop ${prop.id} center\n`;
                          draft.script = blocks.map((item) => item.text).join("\n");
                        }
                        return draft;
                      })
                    }
                  >
                    <img src={api.fileUrl(prop.path)} alt={prop.name} />
                    <span>{prop.name}</span>
                  </button>
                ))}
            </div>
          </div>
          <h2>Music and SFX</h2>
          <div className="section">
            <label className="field">
              Scene music
              <select
                value={currentScene?.music || ""}
                onChange={(e) =>
                  updateProject((draft) => {
                    draft.script = replaceSceneDirective(draft.script, selectedScene, "music", `${e.target.value} 0.22`);
                    return draft;
                  })
                }
              >
                <option value="">None</option>
                {music.map((item) => (
                  <option key={item.id} value={item.id}>{item.name}</option>
                ))}
              </select>
            </label>
            <div className="row wrap">
              {sfx.map((item) => (
                <button
                  key={item.id}
                  className="btn"
                  onClick={() =>
                    updateProject((draft) => {
                      const blocks = sceneBlocks(draft.script);
                      if (blocks[selectedScene]) {
                        blocks[selectedScene].text = `${blocks[selectedScene].text.trimEnd()}\n@sfx ${item.id} 0.2 0.7\n`;
                        draft.script = blocks.map((scene) => scene.text).join("\n");
                      }
                      return draft;
                    })
                  }
                >
                  {item.name}
                </button>
              ))}
            </div>
          </div>
        </aside>

        <main className="stage">
          <div className="stage-toolbar">
            <label className="field" style={{ margin: 0 }}>
              Zoom
              <input
                type="range"
                min={0.7}
                max={1.6}
                step={0.01}
                value={project.camera.zoom}
                onChange={(e) =>
                  updateProject((draft) => {
                    draft.camera.zoom = Number(e.target.value);
                    draft.script = replaceSceneDirective(
                      draft.script,
                      selectedScene,
                      "camera",
                      `zoom ${draft.camera.zoom.toFixed(2)} pan ${draft.camera.panX} ${draft.camera.panY}`
                    );
                    return draft;
                  })
                }
              />
            </label>
            <label className="field" style={{ margin: 0 }}>
              Pan X
              <input
                type="range"
                min={-180}
                max={180}
                step={1}
                value={project.camera.panX}
                onChange={(e) =>
                  updateProject((draft) => {
                    draft.camera.panX = Number(e.target.value);
                    draft.script = replaceSceneDirective(
                      draft.script,
                      selectedScene,
                      "camera",
                      `zoom ${draft.camera.zoom} pan ${draft.camera.panX} ${draft.camera.panY}`
                    );
                    return draft;
                  })
                }
              />
            </label>
            <label className="field" style={{ margin: 0 }}>
              Pan Y
              <input
                type="range"
                min={-120}
                max={120}
                step={1}
                value={project.camera.panY}
                onChange={(e) =>
                  updateProject((draft) => {
                    draft.camera.panY = Number(e.target.value);
                    draft.script = replaceSceneDirective(
                      draft.script,
                      selectedScene,
                      "camera",
                      `zoom ${draft.camera.zoom} pan ${draft.camera.panX} ${draft.camera.panY}`
                    );
                    return draft;
                  })
                }
              />
            </label>
            <span className="muted">{time.toFixed(2)}s / {(project.timeline.duration || 0).toFixed(2)}s</span>
          </div>
          <div className="stage-toolbar">
            <span className="muted">{selection ? `${selection.kind}: ${selection.id}` : "Click a character or prop to stage it"}</span>
            <button className="btn" disabled={!selection} onClick={() => selection && applySelectionPatch({ flip: !currentTransform(project, selection, time).flip })}>
              Flip
            </button>
            <button
              className="btn"
              disabled={!selection}
              onClick={() => selection && applySelectionPatch({ z: currentTransform(project, selection, time).z + 1 })}
            >
              Bring forward
            </button>
            <button
              className="btn"
              disabled={!selection}
              onClick={() => selection && applySelectionPatch({ z: currentTransform(project, selection, time).z - 1 })}
            >
              Send back
            </button>
          </div>
          <div
            className="canvas-wrap"
            onDragOver={(event) => {
              event.preventDefault();
              event.dataTransfer.dropEffect = "copy";
            }}
            onDrop={(event) => {
              event.preventDefault();
              const characterId = event.dataTransfer.getData("application/x-inkcast-character");
              const propId = event.dataTransfer.getData("application/x-inkcast-prop");
              const canvas = canvasRef.current;
              if ((!characterId && !propId) || !canvas) return;
              const screen = canvasPoint(canvas, event.clientX, event.clientY);
              const world = worldPoint(project, time, screen.x, screen.y);
              if (propId) {
                updateProject((draft) => {
                  const blocks = sceneBlocks(draft.script);
                  if (blocks[selectedScene] && !blocks[selectedScene].text.includes(`@prop ${propId}`)) {
                    blocks[selectedScene].text = `${blocks[selectedScene].text.trimEnd()}\n@prop ${propId} center\n`;
                    draft.script = blocks.map((item) => item.text).join("\n");
                  }
                  const scene = (draft.timeline.scenes || draft.scenes || [])[selectedScene];
                  if (scene && !scene.props.some((item) => item.id === propId)) {
                    scene.props.push({ id: propId, position: "center" });
                  }
                  draft.props = draft.props || [];
                  if (!draft.props.some((item) => item.id === propId)) draft.props.push({ id: propId, position: "center" });
                  ensureSceneLayout(draft, selectedScene);
                  writeStageTransform(
                    draft,
                    "prop",
                    propId,
                    time,
                    {
                      x: Math.max(0.05, Math.min(0.95, world.x / (draft.width || 1280))),
                      y: Math.max(0.2, Math.min(0.95, world.y / (draft.height || 720))),
                      scale: 0.42,
                      flip: false,
                      z: 4,
                    },
                    false
                  );
                  return draft;
                });
                setSelection({ kind: "prop", id: propId });
                return;
              }
              updateProject((draft) => {
                const character = characters.find((item) => item.id === characterId);
                if (!character) return draft;
                let member = draft.cast.find((item) => item.characterId === characterId);
                if (!member) {
                  member = {
                    id: character.id,
                    characterId: character.id,
                    name: character.name.toUpperCase(),
                    voice: character.defaultVoice || "af_heart",
                    engine: draft.settings.defaultEngine,
                    position: draft.cast.length % 2 === 0 ? "left" : "right",
                    scale: 1,
                  };
                  draft.cast.push(member);
                }
                const sceneIndex = selectedScene;
                ensureSceneLayout(draft, sceneIndex);
                const transform = {
                  ...defaultCharacterTransform(member, draft.cast.length - 1),
                  x: Math.max(0.05, Math.min(0.95, world.x / (draft.width || 1280))),
                  y: Math.max(0.4, Math.min(1.05, world.y / (draft.height || 720))),
                };
                writeStageTransform(draft, "character", member.id, time, transform, false);
                return draft;
              });
              setSelection({ kind: "character", id: characterId });
              setSelectedChar(characterId);
            }}
          >
            <canvas
              ref={canvasRef}
              aria-label="Scene preview"
              onPointerDown={(event) => {
                const canvas = canvasRef.current;
                if (!canvas) return;
                canvas.setPointerCapture(event.pointerId);
                const screen = canvasPoint(canvas, event.clientX, event.clientY);
                const world = worldPoint(project, time, screen.x, screen.y);
                const handle = previewer.current.hitHandle(world.x, world.y, selection);
                const hit = handle ? previewer.current.items.find((item) => item.kind === selection?.kind && item.id === selection.id) : previewer.current.hitTest(world.x, world.y);
                if (!hit) {
                  setSelection(null);
                  return;
                }
                setSelection({ kind: hit.kind, id: hit.id });
                if (hit.kind === "character") setSelectedChar(hit.id);
                pushHistory(project);
                dragRef.current = {
                  mode: handle ? "scale" : "move",
                  kind: hit.kind,
                  id: hit.id,
                  origin: { ...hit.transform },
                  startX: world.x,
                  startY: world.y,
                };
              }}
              onPointerMove={(event) => {
                const drag = dragRef.current;
                const canvas = canvasRef.current;
                if (!drag || !canvas) return;
                const screen = canvasPoint(canvas, event.clientX, event.clientY);
                const world = worldPoint(project, time, screen.x, screen.y);
                const width = project.width || 1280;
                const height = project.height || 720;
                let next = { ...drag.origin };
                let nextGuides: { x?: number | null; y?: number | null } = {};
                if (drag.mode === "move") {
                  const rawX = drag.origin.x + (world.x - drag.startX) / width;
                  const rawY = drag.origin.y + (world.y - drag.startY) / height;
                  const others = previewer.current.items.filter((item) => !(item.kind === drag.kind && item.id === drag.id));
                  const snapX = snapValue(rawX, [0.22, 0.5, 0.78, ...others.map((item) => item.transform.x)]);
                  const snapY = snapValue(rawY, [0.78, 0.96, ...others.map((item) => item.transform.y)]);
                  next = { ...next, x: snapX.value, y: snapY.value };
                  nextGuides = { x: snapX.guide, y: snapY.guide };
                } else {
                  const cx = width * drag.origin.x;
                  const cy = drag.kind === "character" ? height * drag.origin.y : height * drag.origin.y;
                  const startDist = Math.max(12, Math.hypot(drag.startX - cx, drag.startY - cy));
                  const dist = Math.max(12, Math.hypot(world.x - cx, world.y - cy));
                  next = { ...next, scale: drag.origin.scale * (dist / startDist) };
                }
                setGuides(nextGuides);
                updateProject((draft) => {
                  writeStageTransform(draft, drag.kind, drag.id, time, next, Boolean(clipAtTime(draft, time)));
                  return draft;
                }, false);
              }}
              onPointerUp={() => {
                dragRef.current = null;
                setGuides({});
              }}
            />
          </div>
        </main>

        <aside className="panel right">
          <h2>Script</h2>
          <div className="section">
            <textarea
              className="script"
              value={project.script}
              onChange={(e) => updateProject((draft) => ({ ...draft, script: e.target.value }))}
            />
            <p className="help">
              Use <code># Scene:</code> for shot changes. Lines look like <code>MIRA [happy] [wave] [voice:af_heart] [speed:1.05]: Hello {"{pause 0.3}"}</code>.
              Directives: <code>@bg</code> <code>@camera</code> <code>@music</code> <code>@sfx</code> <code>@prop</code>.
            </p>
            {project.parseErrors?.length ? <p className="bad">{project.parseErrors.join(" · ")}</p> : null}
          </div>
          <h2>Line settings</h2>
          <div className="section">
            {selectedLine && "clip" in selectedLine && selectedLine.clip ? (
              <LineSettings
                clip={selectedLine.clip}
                engines={engines}
                onChange={(clip) =>
                  updateProject((draft) => {
                    for (const track of draft.timeline.tracks) {
                      const idx = track.clips.findIndex((c) => c.id === clip.id);
                      if (idx >= 0) track.clips[idx] = clip;
                    }
                    draft.script = patchClipInScript(draft.script, clip.text, {
                      emotion: clip.emotion,
                      action: clip.action,
                      voice: clip.voice,
                      engine: clip.engine,
                      speed: clip.speed,
                      pitch: clip.pitch,
                    });
                    return draft;
                  })
                }
              />
            ) : selectedLine && "audio" in selectedLine && selectedLine.audio ? (
              <div className="card">
                <strong>{selectedLine.audio.kind.toUpperCase()} · {selectedLine.audio.assetId}</strong>
                <label className="field">Start
                  <input
                    type="number"
                    step={0.05}
                    value={selectedLine.audio.start}
                    onChange={(e) =>
                      updateProject((draft) => {
                        const clip = (draft.timeline.audio || []).find((item) => item.id === selectedLine.audio.id);
                        if (clip) clip.start = Number(e.target.value);
                        return draft;
                      })
                    }
                  />
                </label>
                <label className="field">Volume
                  <input
                    type="range"
                    min={0}
                    max={1}
                    step={0.01}
                    value={selectedLine.audio.volume}
                    onChange={(e) =>
                      updateProject((draft) => {
                        const clip = (draft.timeline.audio || []).find((item) => item.id === selectedLine.audio.id);
                        if (clip) clip.volume = Number(e.target.value);
                        return draft;
                      })
                    }
                  />
                </label>
              </div>
            ) : (
              <p className="muted">Select a clip on the timeline to edit voice, speed, pitch, emotion, timing, or mix volume.</p>
            )}
            <label className="field">
              Project name
              <input
                value={project.name}
                onChange={(e) => updateProject((draft) => ({ ...draft, name: e.target.value }))}
              />
            </label>
          </div>
        </aside>
      </div>

      <section className="timeline">
        <div className="timeline-controls">
          <button
            className="btn primary"
            onClick={() => {
              setPlaying((p) => {
                if (!p) {
                  playStart.current = performance.now();
                  playOrigin.current = time;
                }
                return !p;
              });
            }}
          >
            {playing ? "Pause" : "Play"}
          </button>
          <button className="btn" onClick={() => { setPlaying(false); setTime(0); }}>Stop</button>
          <button className="btn" onClick={() => setShowExport(true)}>Export</button>
          <input
            type="range"
            min={0}
            max={Math.max(0.1, project.timeline.duration || 0.1)}
            step={0.01}
            value={time}
            onChange={(e) => { setPlaying(false); setTime(Number(e.target.value)); }}
            style={{ flex: 1 }}
          />
        </div>
        <div className="tracks">
          {(project.timeline.tracks.length ? project.timeline.tracks : project.cast.map((m) => ({
            id: m.id, characterId: m.characterId, name: m.name, position: m.position, clips: [],
          }))).map((track) => (
            <TimelineTrack
              key={track.id}
              track={track}
              duration={Math.max(project.timeline.duration || 1, 1)}
              time={time}
              selectedClip={selectedClip}
              onSelect={setSelectedClip}
              onRetime={async (clipId, start) => {
                const next = await api.retime(project, clipId, start);
                pushHistory(project);
                setProject(next);
              }}
            />
          ))}
          {(project.timeline.audio || []).length ? (
            <AudioLane
              clips={project.timeline.audio || []}
              duration={Math.max(project.timeline.duration || 1, 1)}
              time={time}
              selectedClip={selectedClip}
              onSelect={setSelectedClip}
              onRetime={async (clipId, start) => {
                const next = await api.retime(project, clipId, start);
                pushHistory(project);
                setProject(next);
              }}
            />
          ) : null}
        </div>
      </section>

      <footer className="statusbar">
        <span>{status}</span>
        <div className="progress"><span style={{ width: `${Math.round(progress * 100)}%` }} /></div>
        <span>{SHORTCUTS}</span>
      </footer>

      {showWizard && (
        <SetupWizard
          status={setup}
          busy={busy}
          onClose={() => setShowWizard(false)}
          onRun={async () => {
            const { jobId } = await api.setupRun();
            await runJob(jobId);
            const st = await api.setupStatus();
            setSetup(st);
            await refreshLibrary();
          }}
        />
      )}
      {showExport && (
        <ExportDialog
          project={project}
          onClose={() => setShowExport(false)}
          onExport={async (format, width, height, fps, burn, srt) => {
            const next = clone(project);
            next.settings.burnSubtitles = burn;
            next.settings.exportSrt = srt;
            setProject(next);
            const ext = format === "frames" ? "png" : format;
            const path = window.inkcast && format !== "frames" ? await window.inkcast.saveExport(project.name, ext) : undefined;
            const { jobId } = await api.exportMedia(next, format, { width, height, fps, path });
            const job = await runJob(jobId);
            setStatus(`Exported ${(job.result as { path: string }).path}`);
            setShowExport(false);
          }}
        />
      )}
      {showBuilder && (
        <CharacterBuilder
          characters={characters}
          selectedId={selectedChar}
          onClose={() => setShowBuilder(false)}
          onSaved={async (character) => {
            await refreshLibrary();
            setSelectedChar(character.id);
            setStatus(`Saved ${character.name}`);
          }}
        />
      )}
      {showEditor && (
        <CharacterEditor
          characters={characters}
          selectedId={selectedChar}
          onClose={() => setShowEditor(false)}
          onImport={async () => {
            const dir = window.inkcast ? await window.inkcast.openDirectory() : prompt("Folder with layered PNG art");
            if (!dir) return;
            const id = prompt("Character id", "custom") || "custom";
            const name = prompt("Character name", "Custom") || "Custom";
            await api.importCharacter(dir, id, name);
            await refreshLibrary();
          }}
          onSave={async (id, name, voice) => {
            await api.updateCharacter(id, { name, defaultVoice: voice });
            await refreshLibrary();
          }}
        />
      )}
      {showSettings && settings && (
        <SettingsDialog
          settings={settings}
          engines={engines}
          appVersion={appVersion}
          onClose={() => setShowSettings(false)}
          onCheckUpdates={() => {
            setUpdateManual(true);
            void window.inkcast?.checkForUpdates(true);
          }}
          onSave={async (next) => {
            const saved = await api.saveSettings(next);
            setSettings(saved);
            await window.inkcast?.reloadUpdateAuth();
            updateProject((draft) => {
              draft.settings.defaultEngine = saved.defaultEngine;
              draft.settings.sampleRate = saved.sampleRate;
              draft.settings.burnSubtitles = saved.burnSubtitles;
              draft.settings.exportSrt = saved.exportSrt;
              return draft;
            });
            setShowSettings(false);
          }}
        />
      )}
      {updateOpen && (
        <UpdateDialog
          version={updateVersion}
          notes={updateNotes}
          status={updateStatus}
          percent={updatePercent}
          ready={updateReady}
          busy={updateBusy}
          manual={updateManual}
          onDownload={async () => {
            setUpdateBusy(true);
            setUpdateStatus("Starting download…");
            try {
              await window.inkcast?.downloadUpdate();
            } catch (err) {
              setUpdateBusy(false);
              setUpdateStatus(String(err));
            }
          }}
          onInstall={() => {
            void window.inkcast?.installUpdate();
          }}
          onClose={() => setUpdateOpen(false)}
        />
      )}
    </div>
  );
}

function LineSettings({
  clip, engines, onChange,
}: {
  clip: Clip;
  engines: EngineStatus[];
  onChange: (clip: Clip) => void;
}) {
  const engine = engines.find((item) => item.id === (clip.engine || "kokoro"));
  return (
    <div className="card">
      <div className="muted">{clip.text}</div>
      <label className="field">Start
        <input type="number" step={0.05} value={clip.start} onChange={(e) => onChange({ ...clip, start: Number(e.target.value) })} />
      </label>
      <label className="field">Engine
        <select value={clip.engine || "kokoro"} onChange={(e) => onChange({ ...clip, engine: e.target.value })}>
          {engines.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
        </select>
      </label>
      <label className="field">Voice
        <select value={clip.voice || ""} onChange={(e) => onChange({ ...clip, voice: e.target.value })}>
          {(engine?.voices || []).map((voice) => <option key={voice.id} value={voice.id}>{voice.name}</option>)}
        </select>
      </label>
      <label className="field">Speed
        <input type="range" min={0.5} max={2} step={0.01} value={clip.speed ?? 1} onChange={(e) => onChange({ ...clip, speed: Number(e.target.value) })} />
      </label>
      <label className="field">Pitch
        <input type="range" min={0.5} max={2} step={0.01} value={clip.pitch ?? 1} onChange={(e) => onChange({ ...clip, pitch: Number(e.target.value) })} />
      </label>
      <label className="field">Emotion
        <select value={clip.emotion} onChange={(e) => onChange({ ...clip, emotion: e.target.value })}>
          {["neutral", "happy", "angry", "sad", "surprised"].map((v) => <option key={v}>{v}</option>)}
        </select>
      </label>
      <label className="field">Action
        <select value={clip.action} onChange={(e) => onChange({ ...clip, action: e.target.value })}>
          {["idle", "wave", "point", "think", "shrug", "nod", "walk", "enter", "exit"].map((v) => <option key={v}>{v}</option>)}
        </select>
      </label>
      <p className="help">Voice, speed, pitch, and engine changes apply the next time you generate voices.</p>
    </div>
  );
}

function TimelineTrack({
  track, duration, time, selectedClip, onSelect, onRetime,
}: {
  track: Track;
  duration: number;
  time: number;
  selectedClip: string | null;
  onSelect: (id: string) => void;
  onRetime: (clipId: string, start: number) => void;
}) {
  const laneRef = useRef<HTMLDivElement | null>(null);
  return (
    <div className="track">
      <div>{track.name}</div>
      <div className="track-lane" ref={laneRef}>
        <div className="playhead" style={{ left: `${(time / duration) * 100}%` }} />
        {track.clips.map((clip) => (
          <div
            key={clip.id}
            className="clip"
            style={{
              left: `${(clip.start / duration) * 100}%`,
              width: `${Math.max(4, (clip.duration / duration) * 100)}%`,
              outline: selectedClip === clip.id ? "2px solid #3dd6c6" : undefined,
            }}
            onMouseDown={(event) => {
              onSelect(clip.id);
              const lane = laneRef.current;
              if (!lane) return;
              const startX = event.clientX;
              const origin = clip.start;
              let latest = origin;
              const onMove = (ev: MouseEvent) => {
                const dx = ev.clientX - startX;
                const delta = (dx / lane.clientWidth) * duration;
                latest = Math.max(0, origin + delta);
              };
              const onUp = () => {
                window.removeEventListener("mousemove", onMove);
                window.removeEventListener("mouseup", onUp);
                if (Math.abs(latest - origin) > 0.01) onRetime(clip.id, latest);
              };
              window.addEventListener("mousemove", onMove);
              window.addEventListener("mouseup", onUp);
            }}
          >
            <Waveform peaks={clip.waveform || []} />
            {clip.text}
          </div>
        ))}
      </div>
    </div>
  );
}

function AudioLane({
  clips, duration, time, selectedClip, onSelect, onRetime,
}: {
  clips: NonNullable<Project["timeline"]["audio"]>;
  duration: number;
  time: number;
  selectedClip: string | null;
  onSelect: (id: string) => void;
  onRetime: (clipId: string, start: number) => void;
}) {
  const laneRef = useRef<HTMLDivElement | null>(null);
  return (
    <div className="track">
      <div>Music / SFX</div>
      <div className="track-lane" ref={laneRef}>
        <div className="playhead" style={{ left: `${(time / duration) * 100}%` }} />
        {clips.map((clip) => (
          <div
            key={clip.id}
            className={`clip ${clip.kind}`}
            style={{
              left: `${(clip.start / duration) * 100}%`,
              width: `${Math.max(4, (clip.duration / duration) * 100)}%`,
              outline: selectedClip === clip.id ? "2px solid #3dd6c6" : undefined,
            }}
            onMouseDown={(event) => {
              onSelect(clip.id);
              const lane = laneRef.current;
              if (!lane) return;
              const startX = event.clientX;
              const origin = clip.start;
              let latest = origin;
              const onMove = (ev: MouseEvent) => {
                latest = Math.max(0, origin + ((ev.clientX - startX) / lane.clientWidth) * duration);
              };
              const onUp = () => {
                window.removeEventListener("mousemove", onMove);
                window.removeEventListener("mouseup", onUp);
                if (Math.abs(latest - origin) > 0.01) onRetime(clip.id, latest);
              };
              window.addEventListener("mousemove", onMove);
              window.addEventListener("mouseup", onUp);
            }}
          >
            {clip.kind} · {clip.assetId} · {Math.round(clip.volume * 100)}%
          </div>
        ))}
      </div>
    </div>
  );
}

function Waveform({ peaks }: { peaks: number[] }) {
  const ref = useRef<HTMLCanvasElement | null>(null);
  useEffect(() => {
    const canvas = ref.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    canvas.width = 160;
    canvas.height = 14;
    ctx.clearRect(0, 0, 160, 14);
    ctx.fillStyle = "#d7e4ff";
    peaks.forEach((peak, i) => {
      const x = (i / Math.max(peaks.length, 1)) * 160;
      const h = Math.max(1, peak * 14);
      ctx.fillRect(x, 14 - h, 1.2, h);
    });
  }, [peaks]);
  return <canvas ref={ref} />;
}

function SetupWizard({
  status, busy, onClose, onRun,
}: {
  status: SetupStatus | null;
  busy: boolean;
  onClose: () => void;
  onRun: () => Promise<void>;
}) {
  const rows = [
    ["FFmpeg", status?.ffmpeg],
    ["eSpeak NG", status?.espeak],
    ["Rhubarb Lip Sync", status?.rhubarb],
    ["Kokoro-82M", status?.kokoro],
    ["Piper", status?.piper],
  ] as const;
  return (
    <div className="modal-backdrop">
      <div className="modal">
        <h3>First-run setup</h3>
        <p className="help">
          InkCast runs fully offline after this one-time download. Setup installs FFmpeg and eSpeak NG when they are missing,
          then downloads Kokoro, Piper, and Rhubarb.
        </p>
        {rows.map(([label, ok]) => (
          <div className="check" key={label}><span>{label}</span><span className={ok ? "ok" : "bad"}>{ok ? "Ready" : "Missing"}</span></div>
        ))}
        <div className="row" style={{ marginTop: 14 }}>
          <button className="btn primary" disabled={busy} onClick={onRun}>Install tools and models</button>
          <button className="btn" onClick={onClose}>Continue</button>
        </div>
      </div>
    </div>
  );
}

function ExportDialog({
  project, onClose, onExport,
}: {
  project: Project;
  onClose: () => void;
  onExport: (format: string, width: number, height: number, fps: number, burn: boolean, srt: boolean) => Promise<void>;
}) {
  const [format, setFormat] = useState("mp4");
  const [width, setWidth] = useState(project.width);
  const [height, setHeight] = useState(project.height);
  const [fps, setFps] = useState(project.fps);
  const [burn, setBurn] = useState(project.settings.burnSubtitles !== false);
  const [srt, setSrt] = useState(project.settings.exportSrt !== false);
  return (
    <div className="modal-backdrop">
      <div className="modal">
        <h3>Export</h3>
        <label className="field">Format
          <select value={format} onChange={(e) => setFormat(e.target.value)}>
            <option value="mp4">MP4 video</option>
            <option value="wav">WAV audio</option>
            <option value="mp3">MP3 audio</option>
            <option value="frames">PNG frames</option>
            <option value="srt">SRT subtitles</option>
          </select>
        </label>
        <div className="row">
          <label className="field">Width<input type="number" value={width} onChange={(e) => setWidth(Number(e.target.value))} /></label>
          <label className="field">Height<input type="number" value={height} onChange={(e) => setHeight(Number(e.target.value))} /></label>
          <label className="field">FPS<input type="number" value={fps} onChange={(e) => setFps(Number(e.target.value))} /></label>
        </div>
        <label className="field checkline"><input type="checkbox" checked={burn} onChange={(e) => setBurn(e.target.checked)} /> Burn subtitles into the video</label>
        <label className="field checkline"><input type="checkbox" checked={srt} onChange={(e) => setSrt(e.target.checked)} /> Also write an SRT file</label>
        <div className="row">
          <button className="btn primary" onClick={() => onExport(format, width, height, fps, burn, srt)}>Export</button>
          <button className="btn" onClick={onClose}>Cancel</button>
        </div>
      </div>
    </div>
  );
}

function CharacterEditor({
  characters, selectedId, onClose, onImport, onSave,
}: {
  characters: CharacterMeta[];
  selectedId: string;
  onClose: () => void;
  onImport: () => Promise<void>;
  onSave: (id: string, name: string, voice: string) => Promise<void>;
}) {
  const [picked, setPicked] = useState(selectedId);
  const current = characters.find((c) => c.id === picked) || characters[0];
  const [name, setName] = useState(current?.name || "");
  const [voice, setVoice] = useState(current?.defaultVoice || "af_heart");
  const [emotion, setEmotion] = useState("neutral");
  const [pose, setPose] = useState("idle");
  const [eyes, setEyes] = useState("open");
  const [viseme, setViseme] = useState("X");
  useEffect(() => {
    setName(current?.name || "");
    setVoice(current?.defaultVoice || "af_heart");
  }, [current]);
  const layers = (current?.layers || {}) as Record<string, any>;
  const files = current ? [
    current.hairMode === "back" ? layers.hairBack || "" : "",
    layers.arms?.left?.[pose] || "arm_l_idle.png",
    layers.arms?.right?.[pose] || "arm_r_idle.png",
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
  ].filter(Boolean) : [];
  return (
    <div className="modal-backdrop">
      <div className="modal wide">
        <h3>Character editor</h3>
        <p className="help">
          Built-in rigs include body, head, blinking eyes, brows, Rhubarb visemes, and arm poses.
          Import a folder of layered PNG files named body.png, head.png, eyes_open.png, mouth_A.png, and so on.
        </p>
        <div className="row wrap">
          {characters.map((ch) => (
            <button key={ch.id} className={`btn ${picked === ch.id ? "primary" : ""}`} onClick={() => setPicked(ch.id)}>{ch.name}</button>
          ))}
        </div>
        <div className="rig-preview">
          {current ? files.map((file) => (
            <img key={file} src={api.fileUrl(`${current.folder}/${file}`)} alt="" />
          )) : null}
        </div>
        <div className="row wrap">
          {["neutral", "happy", "angry", "sad", "surprised"].map((item) => (
            <button key={item} className={`btn ${emotion === item ? "primary" : ""}`} onClick={() => setEmotion(item)}>{item}</button>
          ))}
        </div>
        <div className="row wrap">
          {["idle", "wave", "point", "think", "shrug"].map((item) => (
            <button key={item} className={`btn ${pose === item ? "primary" : ""}`} onClick={() => setPose(item)}>{item}</button>
          ))}
        </div>
        <div className="row wrap">
          {["open", "half", "closed"].map((item) => (
            <button key={item} className={`btn ${eyes === item ? "primary" : ""}`} onClick={() => setEyes(item)}>{item}</button>
          ))}
          {["X", "A", "B", "C", "D", "E", "F", "G", "H"].map((item) => (
            <button key={item} className={`btn ${viseme === item ? "primary" : ""}`} onClick={() => setViseme(item)}>{item}</button>
          ))}
        </div>
        <label className="field">Name<input value={name} onChange={(e) => setName(e.target.value)} /></label>
        <label className="field">Default voice<input value={voice} onChange={(e) => setVoice(e.target.value)} /></label>
        <div className="row wrap">
          <button className="btn" onClick={onImport}>Import layered art</button>
          <button className="btn primary" onClick={() => current && onSave(current.id, name, voice)}>Save</button>
          <button className="btn" onClick={onClose}>Close</button>
        </div>
      </div>
    </div>
  );
}

function SettingsDialog({
  settings, engines, appVersion, onClose, onSave, onCheckUpdates,
}: {
  settings: AppSettings;
  engines: EngineStatus[];
  appVersion: string;
  onClose: () => void;
  onSave: (settings: AppSettings) => Promise<void>;
  onCheckUpdates: () => void;
}) {
  const [draft, setDraft] = useState({ ...settings, githubToken: settings.githubToken || "" });
  return (
    <div className="modal-backdrop">
      <div className="modal">
        <h3>Settings</h3>
        <p className="help">InkCast Studio {appVersion}</p>
        <label className="field">Default engine
          <select value={draft.defaultEngine} onChange={(e) => setDraft({ ...draft, defaultEngine: e.target.value })}>
            {engines.map((engine) => <option key={engine.id} value={engine.id}>{engine.name}</option>)}
          </select>
        </label>
        <label className="field">Sample rate
          <select value={draft.sampleRate} onChange={(e) => setDraft({ ...draft, sampleRate: Number(e.target.value) })}>
            <option value={22050}>22050</option>
            <option value={24000}>24000</option>
            <option value={44100}>44100</option>
          </select>
        </label>
        <label className="field">Autosave seconds
          <input type="number" min={2} max={30} value={draft.autosaveSeconds} onChange={(e) => setDraft({ ...draft, autosaveSeconds: Number(e.target.value) })} />
        </label>
        <label className="field checkline"><input type="checkbox" checked={draft.burnSubtitles} onChange={(e) => setDraft({ ...draft, burnSubtitles: e.target.checked })} /> Burn subtitles by default</label>
        <label className="field checkline"><input type="checkbox" checked={draft.exportSrt} onChange={(e) => setDraft({ ...draft, exportSrt: e.target.checked })} /> Write SRT files by default</label>
        <label className="field">GH_TOKEN
          <input
            type="password"
            autoComplete="off"
            value={draft.githubToken}
            placeholder="Needed while the GitHub repository is private"
            onChange={(e) => setDraft({ ...draft, githubToken: e.target.value })}
          />
        </label>
        <p className="help">Private GitHub Releases need a GH_TOKEN with read access to saurabhksrivastava/inkcast-studio. Making the repository public removes that need. Updates keep projects, the virtual environment, and models in user data.</p>
        <div className="row">
          <button className="btn primary" onClick={() => onSave(draft)}>Save settings</button>
          <button className="btn" onClick={onCheckUpdates}>Check for updates</button>
          <button className="btn" onClick={onClose}>Cancel</button>
        </div>
      </div>
    </div>
  );
}

function UpdateDialog({
  version, notes, status, percent, ready, busy, manual, onDownload, onInstall, onClose,
}: {
  version: string;
  notes: string;
  status: string;
  percent: number;
  ready: boolean;
  busy: boolean;
  manual: boolean;
  onDownload: () => Promise<void>;
  onInstall: () => void;
  onClose: () => void;
}) {
  const title = version ? `Update available v${version}` : manual ? "Check for updates" : "Updates";
  return (
    <div className="modal-backdrop">
      <div className="modal">
        <h3>{title}</h3>
        {status && <p className="help">{status}</p>}
        {notes && <div className="update-notes">{notes}</div>}
        {(busy || ready || percent > 0) && (
          <div className="update-progress">
            <div className="progress"><span style={{ width: `${Math.max(0, Math.min(100, percent))}%` }} /></div>
          </div>
        )}
        <div className="row">
          {version && !ready && (
            <button className="btn primary" disabled={busy} onClick={() => void onDownload()}>Download</button>
          )}
          {ready && (
            <button className="btn primary" onClick={onInstall}>Install/Restart</button>
          )}
          <button className="btn" onClick={onClose}>Close</button>
        </div>
      </div>
    </div>
  );
}
