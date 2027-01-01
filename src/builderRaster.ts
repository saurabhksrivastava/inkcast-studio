export function svgDataUrl(svg: string): string {
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
}

function loadImage(src: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.onload = () => resolve(img);
    img.onerror = () => reject(new Error("Could not rasterize SVG layer"));
    img.src = src;
  });
}

export async function rasterizeSvg(svg: string, width: number, height: number): Promise<string> {
  const img = await loadImage(svgDataUrl(svg));
  const canvas = document.createElement("canvas");
  canvas.width = width;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  if (!ctx) throw new Error("Canvas unavailable");
  ctx.drawImage(img, 0, 0, width, height);
  return canvas.toDataURL("image/png");
}

export async function rasterizeLayers(layers: Record<string, string>, width = 420, height = 720): Promise<Record<string, string>> {
  const out: Record<string, string> = {};
  for (const [key, svg] of Object.entries(layers)) {
    out[key] = await rasterizeSvg(svg, width, height);
  }
  return out;
}

export function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result || ""));
    reader.onerror = () => reject(new Error("Could not read image"));
    reader.readAsDataURL(file);
  });
}
