import type { Color, TierView } from '../api.ts';

/** Parse filter colour arguments "R G B [A]" into a Color. */
export function parseColor(argumentText: string | undefined): Color | null {
  if (argumentText === undefined) {
    return null;
  }
  const channels = argumentText.trim().split(/\s+/).map(Number);
  if (channels.length < 3 || channels.some(Number.isNaN)) {
    return null;
  }
  const [red = 0, green = 0, blue = 0, alpha = 255] = channels;
  return { red, green, blue, alpha };
}

export function colorToCss(color: Color): string {
  const alpha = color.alpha / 255;
  return `rgba(${String(color.red)}, ${String(color.green)}, ${String(color.blue)}, ${alpha.toFixed(3)})`;
}

export function colorToHex(color: Color): string {
  return `#${[color.red, color.green, color.blue].map((channel) => channel.toString(16).padStart(2, '0')).join('')}`;
}

export function hexToColor(hex: string, alpha: number): Color {
  const value = Number.parseInt(hex.slice(1), 16);
  return { red: (value >> 16) & 255, green: (value >> 8) & 255, blue: value & 255, alpha };
}

const NORMAL_TEXT: Color = { red: 200, green: 200, blue: 200, alpha: 255 };
const RARITY_TEXT_COLORS: Partial<Record<string, Color>> = {
  Normal: NORMAL_TEXT,
  Magic: { red: 136, green: 136, blue: 255, alpha: 255 },
  Rare: { red: 255, green: 255, blue: 119, alpha: 255 },
  Unique: { red: 175, green: 96, blue: 37, alpha: 255 },
};
const DEFAULT_BACKGROUND: Color = { red: 0, green: 0, blue: 0, alpha: 240 };
const DEFAULT_FONT_SIZE = 32;

function firstQuoted(argumentText: string): string | null {
  const match = /"([^"]+)"/.exec(argumentText);
  return match?.[1] ?? null;
}

/** What the dropped label would say: first BaseType, else first Class, else the tier key. */
export function labelText(tier: TierView): string {
  for (const keyword of ['BaseType', 'Class']) {
    const condition = tier.conditions.find((line) => line.startsWith(`${keyword} `));
    const name = condition === undefined ? null : firstQuoted(condition);
    if (name !== null) {
      return name;
    }
  }
  return tier.key;
}

export interface LabelStyle {
  fontSize: number;
  text: Color;
  border: Color | null;
  background: Color;
}

export function effectiveLabelStyle(tier: TierView): LabelStyle {
  const rarityCondition = tier.conditions.find((line) => line.startsWith('Rarity '));
  const rarityName = rarityCondition?.split(/\s+/).find((word) => word in RARITY_TEXT_COLORS) ?? 'Normal';
  const fontSize = Number(tier.actions['SetFontSize'] ?? DEFAULT_FONT_SIZE);
  return {
    fontSize: Number.isNaN(fontSize) ? DEFAULT_FONT_SIZE : fontSize,
    text: parseColor(tier.actions['SetTextColor']) ?? RARITY_TEXT_COLORS[rarityName] ?? NORMAL_TEXT,
    border: parseColor(tier.actions['SetBorderColor']),
    background: parseColor(tier.actions['SetBackgroundColor']) ?? DEFAULT_BACKGROUND,
  };
}
