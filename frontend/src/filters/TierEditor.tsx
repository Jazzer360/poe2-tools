import { Save, X } from 'lucide-react';
import { useState } from 'react';
import type { Color, TierOverride, TierStyle, TierView, Visibility } from '../api.ts';
import { colorToHex, hexToColor, parseColor } from './filterStyle.ts';

const GAME_COLORS = [
  'Red',
  'Green',
  'Blue',
  'Brown',
  'White',
  'Yellow',
  'Cyan',
  'Grey',
  'Orange',
  'Pink',
  'Purple',
] as const;
const ICON_SHAPES = [
  'Circle',
  'Diamond',
  'Hexagon',
  'Square',
  'Star',
  'Triangle',
  'Cross',
  'Moon',
  'Raindrop',
  'Kite',
  'Pentagon',
  'UpsideDownHouse',
] as const;
type GameColor = (typeof GAME_COLORS)[number];
type IconShape = (typeof ICON_SHAPES)[number];
type ColorField = 'text_color' | 'border_color' | 'background_color';
const COLOR_FIELDS: { field: ColorField; label: string; action: string }[] = [
  { field: 'text_color', label: 'Text', action: 'SetTextColor' },
  { field: 'border_color', label: 'Border', action: 'SetBorderColor' },
  { field: 'background_color', label: 'Background', action: 'SetBackgroundColor' },
];
const FALLBACK_COLOR: Color = { red: 255, green: 255, blue: 255, alpha: 255 };

interface TierEditorProps {
  tier: TierView;
  existing: TierOverride | undefined;
  onSave: (override: TierOverride) => void;
  onClose: () => void;
}

function isGameColor(value: string): value is GameColor {
  return (GAME_COLORS as readonly string[]).includes(value);
}
function isIconShape(value: string): value is IconShape {
  return (ICON_SHAPES as readonly string[]).includes(value);
}

export function TierEditor({ tier, existing, onSave, onClose }: TierEditorProps) {
  const [visibility, setVisibility] = useState<Visibility | null>(existing?.visibility ?? null);
  const [style, setStyle] = useState<TierStyle>(existing?.style ?? {});

  const update = (changes: Partial<TierStyle>) => {
    setStyle((previous) => ({ ...previous, ...changes }));
  };

  const colorEditor = ({ field, label, action }: (typeof COLOR_FIELDS)[number]) => {
    const current = style[field] ?? null;
    const shown = current ?? parseColor(tier.actions[action]) ?? FALLBACK_COLOR;
    return (
      <fieldset key={field}>
        <legend>
          <label>
            <input
              type="checkbox"
              checked={current !== null}
              onChange={(event) => {
                update({ [field]: event.target.checked ? shown : null });
              }}
            />{' '}
            {label} colour
          </label>
        </legend>
        <input
          type="color"
          aria-label={`${label} colour`}
          disabled={current === null}
          value={colorToHex(shown)}
          onChange={(event) => {
            update({ [field]: hexToColor(event.target.value, shown.alpha) });
          }}
        />
        <input
          type="range"
          aria-label={`${label} opacity`}
          min={0}
          max={255}
          disabled={current === null}
          value={shown.alpha}
          onChange={(event) => {
            update({ [field]: { ...shown, alpha: Number(event.target.value) } });
          }}
        />
      </fieldset>
    );
  };

  const removing = (action: 'PlayAlertSound' | 'MinimapIcon' | 'PlayEffect') =>
    (style.remove ?? []).includes(action);
  const toggleRemove = (action: 'PlayAlertSound' | 'MinimapIcon' | 'PlayEffect', enabled: boolean) => {
    const others = (style.remove ?? []).filter((existingAction) => existingAction !== action);
    update({ remove: enabled ? [...others, action] : others });
  };

  return (
    <aside className="tier-editor" aria-label="Tier editor">
      <header>
        <h3>{tier.key}</h3>
        <button type="button" onClick={onClose} aria-label="Close editor">
          <X size={16} aria-hidden />
        </button>
      </header>
      <p className="muted">{tier.conditions.join(' · ')}</p>

      <fieldset>
        <legend>Visibility</legend>
        <select
          value={visibility ?? ''}
          onChange={(event) => {
            const value = event.target.value;
            setVisibility(value === 'Show' || value === 'Hide' ? value : null);
          }}
        >
          <option value="">Unchanged ({tier.base_visibility})</option>
          <option value="Show">Show</option>
          <option value="Hide">Hide</option>
        </select>
      </fieldset>

      <fieldset>
        <legend>
          <label>
            <input
              type="checkbox"
              checked={style.font_size != null}
              onChange={(event) => {
                update({
                  font_size: event.target.checked ? Number(tier.actions['SetFontSize'] ?? 32) : null,
                });
              }}
            />{' '}
            Font size
          </label>
        </legend>
        <input
          type="range"
          aria-label="Font size"
          min={18}
          max={45}
          disabled={style.font_size == null}
          value={style.font_size ?? Number(tier.actions['SetFontSize'] ?? 32)}
          onChange={(event) => {
            update({ font_size: Number(event.target.value) });
          }}
        />{' '}
        {style.font_size ?? tier.actions['SetFontSize'] ?? 'default'}
      </fieldset>

      {COLOR_FIELDS.map(colorEditor)}

      <fieldset>
        <legend>
          Alert sound {tier.actions['PlayAlertSound'] ? `(now: ${tier.actions['PlayAlertSound']})` : ''}
        </legend>
        <select
          aria-label="Alert sound"
          value={style.alert_sound?.sound_id ?? ''}
          onChange={(event) => {
            const soundId = Number(event.target.value);
            update({ alert_sound: event.target.value === '' ? null : { sound_id: soundId, volume: 300 } });
          }}
        >
          <option value="">Unchanged</option>
          {Array.from({ length: 16 }, (_, index) => index + 1).map((soundId) => (
            <option key={soundId} value={soundId}>
              Sound {soundId}
            </option>
          ))}
        </select>
        <label>
          <input
            type="checkbox"
            checked={removing('PlayAlertSound')}
            onChange={(event) => {
              toggleRemove('PlayAlertSound', event.target.checked);
            }}
          />{' '}
          Remove sound
        </label>
      </fieldset>

      <fieldset>
        <legend>
          Minimap icon {tier.actions['MinimapIcon'] ? `(now: ${tier.actions['MinimapIcon']})` : ''}
        </legend>
        <select
          aria-label="Minimap icon colour"
          value={style.minimap_icon?.color ?? ''}
          onChange={(event) => {
            const color = event.target.value;
            update({
              minimap_icon: isGameColor(color)
                ? { size: style.minimap_icon?.size ?? 1, color, shape: style.minimap_icon?.shape ?? 'Circle' }
                : null,
            });
          }}
        >
          <option value="">Unchanged</option>
          {GAME_COLORS.map((color) => (
            <option key={color}>{color}</option>
          ))}
        </select>
        {style.minimap_icon != null && (
          <>
            <select
              aria-label="Minimap icon shape"
              value={style.minimap_icon.shape}
              onChange={(event) => {
                const shape = event.target.value;
                if (isIconShape(shape) && style.minimap_icon != null) {
                  update({ minimap_icon: { ...style.minimap_icon, shape } });
                }
              }}
            >
              {ICON_SHAPES.map((shape) => (
                <option key={shape}>{shape}</option>
              ))}
            </select>
            <select
              aria-label="Minimap icon size"
              value={style.minimap_icon.size}
              onChange={(event) => {
                if (style.minimap_icon != null) {
                  update({ minimap_icon: { ...style.minimap_icon, size: Number(event.target.value) } });
                }
              }}
            >
              <option value={0}>Large</option>
              <option value={1}>Medium</option>
              <option value={2}>Small</option>
            </select>
          </>
        )}
        <label>
          <input
            type="checkbox"
            checked={removing('MinimapIcon')}
            onChange={(event) => {
              toggleRemove('MinimapIcon', event.target.checked);
            }}
          />{' '}
          Remove icon
        </label>
      </fieldset>

      <fieldset>
        <legend>Light beam {tier.actions['PlayEffect'] ? `(now: ${tier.actions['PlayEffect']})` : ''}</legend>
        <select
          aria-label="Light beam colour"
          value={style.light_beam?.color ?? ''}
          onChange={(event) => {
            const color = event.target.value;
            update({
              light_beam: isGameColor(color)
                ? { color, temporary: style.light_beam?.temporary ?? false }
                : null,
            });
          }}
        >
          <option value="">Unchanged</option>
          {GAME_COLORS.map((color) => (
            <option key={color}>{color}</option>
          ))}
        </select>
        {style.light_beam != null && (
          <label>
            <input
              type="checkbox"
              checked={style.light_beam.temporary}
              onChange={(event) => {
                if (style.light_beam != null) {
                  update({ light_beam: { ...style.light_beam, temporary: event.target.checked } });
                }
              }}
            />{' '}
            Temporary
          </label>
        )}
        <label>
          <input
            type="checkbox"
            checked={removing('PlayEffect')}
            onChange={(event) => {
              toggleRemove('PlayEffect', event.target.checked);
            }}
          />{' '}
          Remove beam
        </label>
      </fieldset>

      <button
        type="button"
        className="primary"
        onClick={() => {
          onSave({ key: tier.key, visibility, style });
        }}
      >
        <Save size={16} aria-hidden /> Save override
      </button>
    </aside>
  );
}
