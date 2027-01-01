import { useEffect, useMemo, useState } from "react";
import { api } from "./api";
import { rasterizeLayers, svgDataUrl } from "./builderRaster";
import type { CharacterMeta, CharacterRecipe } from "./types";

const TABS = ["Body", "Face", "Hair", "Attire", "Extras"] as const;

const LABELS: Record<string, string> = {
  attireColor: "Attire color",
  hairColor: "Hair color",
  footwearColor: "Footwear color",
  bodyType: "Body type",
  facialHair: "Facial hair",
  kurta_pajama: "Kurta pajama",
  salwar_kameez: "Salwar kameez",
  nehru_jacket: "Nehru jacket",
  tie_shirt: "Shirt and tie",
  school_uniform: "School uniform",
  lab_coat: "Doctor / lab coat",
  festive_kurta: "Festive kurta",
  lehenga_festive: "Festive lehenga",
  side_part: "Side part",
};

function pretty(value: string): string {
  const text = LABELS[value] || value.replace(/_/g, " ");
  return text.charAt(0).toUpperCase() + text.slice(1);
}

const COLOR_FIELDS = new Set(["skin", "hairColor", "attireColor", "footwearColor"]);

export default function CharacterBuilder({
  characters,
  selectedId,
  onClose,
  onSaved,
}: {
  characters: CharacterMeta[];
  selectedId: string;
  onClose: () => void;
  onSaved: (character: CharacterMeta) => Promise<void> | void;
}) {
  const selected = characters.find((item) => item.id === selectedId);
  const [options, setOptions] = useState<Record<string, string[]>>({});
  const [recipe, setRecipe] = useState<CharacterRecipe | null>(null);
  const [layers, setLayers] = useState<Record<string, string>>({});
  const [tab, setTab] = useState<(typeof TABS)[number]>("Body");
  const [name, setName] = useState(selected?.recipe ? selected.name : "New Character");
  const [characterId, setCharacterId] = useState(selected?.recipe ? selected.id : "");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [pose, setPose] = useState("idle");
  const [viseme, setViseme] = useState("X");

  useEffect(() => {
    api.builderCatalog().then((payload) => {
      setOptions(payload.options);
      const start = (selected?.recipe as CharacterRecipe | undefined) || (payload.defaults as unknown as CharacterRecipe);
      setRecipe(start);
      if (selected?.recipe) {
        setName(selected.name);
        setCharacterId(selected.id);
      }
    }).catch((err) => setError(String(err)));
  }, [selected]);

  useEffect(() => {
    if (!recipe) return;
    let cancelled = false;
    api.builderPreview(recipe as unknown as Record<string, string>).then((payload) => {
      if (!cancelled) setLayers(payload.layers);
    }).catch((err) => setError(String(err)));
    return () => {
      cancelled = true;
    };
  }, [recipe]);

  const previewOrder = useMemo(() => {
    const hairBack = ["long", "wavy", "ponytail", "bun", "braid", "afro", "bob", "curly"].includes(recipe?.hair || "");
    return [
      hairBack ? "hair_back" : "",
      `arm_l_${pose}`,
      `arm_r_${pose}`,
      "body",
      "head",
      "eyes_open",
      "brows_neutral",
      `mouth_${viseme}`,
      "facial",
      "hair",
      "glasses",
      "headwear",
      "accessory",
    ].filter(Boolean);
  }, [pose, viseme, recipe]);

  const patch = (key: keyof CharacterRecipe, value: string) => {
    setRecipe((current) => (current ? { ...current, [key]: value } : current));
  };

  const randomize = () => {
    if (!recipe) return;
    const next = { ...recipe };
    for (const [key, values] of Object.entries(options)) {
      if (!values.length) continue;
      next[key as keyof CharacterRecipe] = values[Math.floor(Math.random() * values.length)];
    }
    setRecipe(next);
    setName("Random Character");
    setCharacterId("");
  };

  const save = async (asNew = false) => {
    if (!recipe) return;
    setBusy(true);
    setError("");
    try {
      const pngs = await rasterizeLayers(layers);
      const saved = (await api.builderSave({
        recipe: recipe as unknown as Record<string, string>,
        name,
        characterId: asNew ? undefined : characterId || undefined,
        layers: pngs,
      })) as CharacterMeta;
      await onSaved(saved);
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy(false);
    }
  };

  const duplicate = async () => {
    if (!selected) return;
    setBusy(true);
    try {
      const copy = (await api.duplicateCharacter(selected.id, `${selected.id}_copy`, `${selected.name} copy`)) as CharacterMeta;
      await onSaved(copy);
    } catch (err) {
      setError(String(err));
    } finally {
      setBusy(false);
    }
  };

  const fieldsForTab: Record<(typeof TABS)[number], (keyof CharacterRecipe)[]> = {
    Body: ["age", "height", "bodyType", "presentation", "skin"],
    Face: ["face", "eyes", "brows", "nose", "facialHair", "glasses"],
    Hair: ["hair", "hairColor"],
    Attire: ["attire", "attireColor", "pattern", "footwear", "footwearColor"],
    Extras: ["headwear", "accessory"],
  };

  return (
    <div className="modal-backdrop">
      <div className="modal builder">
        <div className="builder-head">
          <div>
            <h3>Character builder</h3>
            <p className="help">Assemble a fully rigged, lip-syncable character from original offline vector parts. No internet connection is required.</p>
          </div>
          <button className="btn" onClick={onClose}>Close</button>
        </div>
        <div className="builder-layout">
          <div className="builder-preview">
            <div className="builder-stage">
              {previewOrder.map((key) =>
                layers[key] ? <img key={key} src={svgDataUrl(layers[key])} alt="" /> : null
              )}
            </div>
            <div className="row wrap">
              {["idle", "wave", "point", "think", "shrug"].map((item) => (
                <button key={item} className={`btn ${pose === item ? "primary" : ""}`} onClick={() => setPose(item)}>{item}</button>
              ))}
            </div>
            <div className="row wrap">
              {["X", "A", "B", "C", "D", "E", "F", "G", "H"].map((item) => (
                <button key={item} className={`btn ${viseme === item ? "primary" : ""}`} onClick={() => setViseme(item)}>{item}</button>
              ))}
            </div>
          </div>
          <div className="builder-controls">
            <div className="row wrap">
              {TABS.map((item) => (
                <button key={item} className={`btn ${tab === item ? "primary" : ""}`} onClick={() => setTab(item)}>{item}</button>
              ))}
            </div>
            {recipe && fieldsForTab[tab].map((field) => (
              <div className="builder-field" key={field}>
                <div className="muted">{pretty(field)}</div>
                {COLOR_FIELDS.has(field) ? (
                  <div className="swatch-row">
                    {(options[field] || []).map((value) => (
                      <button
                        key={value}
                        className={`swatch ${recipe[field] === value ? "active" : ""}`}
                        title={value}
                        style={{ background: swatchColor(field, value) }}
                        onClick={() => patch(field, value)}
                      />
                    ))}
                    <input
                      type="color"
                      value={recipe[field].startsWith("#") ? recipe[field] : swatchColor(field, recipe[field])}
                      onChange={(e) => patch(field, e.target.value)}
                    />
                  </div>
                ) : (
                  <div className="chip-row">
                    {(options[field] || []).map((value) => (
                      <button
                        key={value}
                        className={`btn ${recipe[field] === value ? "primary" : ""}`}
                        onClick={() => patch(field, value)}
                      >
                        {pretty(value)}
                      </button>
                    ))}
                  </div>
                )}
              </div>
            ))}
            <label className="field">Character name
              <input value={name} onChange={(e) => setName(e.target.value)} />
            </label>
            {error ? <p className="bad">{error}</p> : null}
            <div className="row wrap">
              <button className="btn" onClick={randomize}>Randomize</button>
              <button className="btn primary" disabled={busy} onClick={() => save(false)}>Save character</button>
              <button className="btn" disabled={busy} onClick={() => save(true)}>Save as new</button>
              <button className="btn" disabled={busy || !selected} onClick={duplicate}>Duplicate selected</button>
            </div>
            <div className="builder-library">
              {characters.filter((item) => item.recipe).map((item) => (
                <button
                  key={item.id}
                  className={`char-card ${characterId === item.id ? "active" : ""}`}
                  onClick={() => {
                    if (!item.recipe) return;
                    setRecipe(item.recipe);
                    setName(item.name);
                    setCharacterId(item.id);
                  }}
                >
                  <img src={api.fileUrl(item.preview)} alt={item.name} />
                  <div>{item.name}</div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function swatchColor(field: string, value: string): string {
  const skins: Record<string, string> = {
    porcelain: "#f6d7c3", light: "#f0c2a0", warm: "#e8b894", tan: "#c9845a",
    brown: "#a86b45", deep: "#7a4a32", rich: "#5a3424", ebony: "#3d241c",
  };
  const hair: Record<string, string> = {
    black: "#1c1412", espresso: "#2a1c18", brown: "#6a3e24", auburn: "#8a3b22",
    copper: "#b85a2a", blonde: "#d8b56a", platinum: "#efe6c9", silver: "#c5c8ce",
    white: "#f2f0ea", blue: "#2d4d8a", pink: "#c45b86",
  };
  const cloth: Record<string, string> = {
    teal: "#209492", navy: "#243656", coral: "#e36b5c", gold: "#d4a017", maroon: "#8a2438",
    ivory: "#f3ead7", forest: "#2f6b45", sky: "#4f8fd6", charcoal: "#2c313c", rose: "#d46a8a",
    saffron: "#e3922d", white: "#f7f4ee",
  };
  if (value.startsWith("#")) return value;
  if (field === "skin") return skins[value] || "#e8b894";
  if (field === "hairColor") return hair[value] || "#2a1c18";
  return cloth[value] || "#209492";
}
