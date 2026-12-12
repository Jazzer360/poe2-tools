import { describe, expect, test } from 'vitest';
import type { TierView } from '../api.ts';
import { colorToHex, effectiveLabelStyle, hexToColor, labelText, parseColor } from './filterStyle.ts';

const tier = (overrides: Partial<TierView>): TierView => ({
  key: 'gold/any',
  type_path: 'gold',
  tier: 'any',
  section: null,
  visibility: 'Show',
  base_visibility: 'Show',
  conditions: [],
  actions: {},
  is_continue: false,
  overridden: false,
  ...overrides,
});

describe('filterStyle', () => {
  test('parses colours with and without alpha', () => {
    expect(parseColor('1 2 3')).toEqual({ red: 1, green: 2, blue: 3, alpha: 255 });
    expect(parseColor('1 2 3 4')).toEqual({ red: 1, green: 2, blue: 3, alpha: 4 });
    expect(parseColor('nope')).toBeNull();
    expect(parseColor(undefined)).toBeNull();
  });

  test('hex round trip', () => {
    expect(hexToColor(colorToHex({ red: 255, green: 16, blue: 0, alpha: 255 }), 100)).toEqual({
      red: 255,
      green: 16,
      blue: 0,
      alpha: 100,
    });
  });

  test('label text prefers BaseType then Class', () => {
    expect(labelText(tier({ conditions: ['Class == "Rings"', 'BaseType == "Gold Ring" "Iron Ring"'] }))).toBe(
      'Gold Ring',
    );
    expect(labelText(tier({ conditions: ['Class == "Rings"'] }))).toBe('Rings');
    expect(labelText(tier({}))).toBe('gold/any');
  });

  test('rarity sets default text colour; explicit action wins', () => {
    expect(effectiveLabelStyle(tier({ conditions: ['Rarity Magic'] })).text.blue).toBe(255);
    expect(
      effectiveLabelStyle(tier({ actions: { SetTextColor: '1 1 1 255', SetFontSize: '40' } })),
    ).toMatchObject({
      fontSize: 40,
      text: { red: 1 },
    });
  });
});
