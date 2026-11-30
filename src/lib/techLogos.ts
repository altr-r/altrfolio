// Shared tech-name → simple-icons slug map. Logos are vendored SVGs under
// public/logos/. A null slug means no logo exists, so the chip stays
// text-only. TechName is the closed set of keys: a stack or skill chip must
// be one of these, so a typo fails the build instead of degrading silently
// to a text-only chip.
export const techLogos = {
  Go: "go",
  Python: "python",
  JavaScript: "javascript",
  React: "react",
  "Node.js": "nodedotjs",
  "Express.js": "express",
  "Tailwind CSS": "tailwindcss",
  PostgreSQL: "postgresql",
  MySQL: "mysql",
  MongoDB: "mongodb",
  Firebase: "firebase",
  "TiDB Cloud": "tidb",
  DaisyUI: "daisyui",
  GORM: null,
} as const;

export type TechName = keyof typeof techLogos;

// Logos too dark to read on the dark card; render them inverted (white).
export const invertedLogos = new Set<string>(["Express.js"]);

export function techLogoSlug(tech: TechName): string | null {
  return techLogos[tech] ?? null;
}

export function techLogoInverted(tech: string): boolean {
  return invertedLogos.has(tech);
}
