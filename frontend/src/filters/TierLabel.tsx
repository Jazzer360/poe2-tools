import type { TierView } from '../api.ts';
import { colorToCss, effectiveLabelStyle, labelText } from './filterStyle.ts';

const PREVIEW_SCALE = 0.5;

/** Approximation of the in-game drop label for a tier. */
export function TierLabel({ tier }: { tier: TierView }) {
  const style = effectiveLabelStyle(tier);
  const hidden = tier.visibility === 'Hide';
  return (
    <span
      className={hidden ? 'tier-label tier-label-hidden' : 'tier-label'}
      style={{
        fontSize: `${String(Math.max(10, style.fontSize * PREVIEW_SCALE))}px`,
        color: colorToCss(style.text),
        background: colorToCss(style.background),
        borderColor: style.border === null ? 'transparent' : colorToCss(style.border),
      }}
    >
      {labelText(tier)}
    </span>
  );
}
