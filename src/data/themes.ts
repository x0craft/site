export type ThemeId =
  | 'obsidian-dark'
  | 'silver-light'
  | 'graphite-ember'
  | 'amethyst-slate'
  | 'black-mage'
  | 'white-mage'
  | 'christmas';

export interface ThemeAssetSet {
  portrait: string;
  portraitFallback: string;
  portraitAlt: string;
  avatar: string;
  avatarFallback: string;
  avatarAlt: string;
  banner: string;
  bannerFallback: string;
  bannerMode: 'default-dark' | 'default-light' | 'scene-right';
}

export interface ThemeDefinition {
  id: ThemeId;
  label: string;
  mode: 'dark' | 'light';
  swatch: string;
  canvasHex: string;
  cardHex: string;
  secondaryHex: string;
  borderHex: string;
  foregroundHex: string;
  mutedForegroundHex: string;
  primaryHex: string;
  primaryTextHex: string;
  accentPurple: string;
  accentOrange: string;
  accentPink: string;
  accentEmerald: string;
  assets: ThemeAssetSet;
  summary: string;
}

export const THEME_STORAGE_KEY = 'x0craft-theme-v2';
export const LEGACY_THEME_STORAGE_KEY = 'x0craft-theme';
export const DEFAULT_THEME_ID: ThemeId = 'christmas';

const DEFAULT_DARK_ASSETS: ThemeAssetSet = {
  portrait: '/assets/x0craft-standing-dark.png',
  portraitFallback: '/assets/x0craft-standing-dark.png',
  portraitAlt: 'x0craft standing portrait in dark mode',
  avatar: '/assets/avatar.png',
  avatarFallback: '/assets/avatar.png',
  avatarAlt: 'x0craft avatar',
  banner: '/assets/x0craft-logo-dark.png',
  bannerFallback: '/assets/x0craft-logo-dark.png',
  bannerMode: 'default-dark',
};

const DEFAULT_LIGHT_ASSETS: ThemeAssetSet = {
  portrait: '/assets/x0craft-standing-light.png',
  portraitFallback: '/assets/x0craft-standing-light.png',
  portraitAlt: 'x0craft standing portrait in light mode',
  avatar: '/assets/avatar.png',
  avatarFallback: '/assets/avatar.png',
  avatarAlt: 'x0craft avatar',
  banner: '/assets/x0craft-logo-light.png',
  bannerFallback: '/assets/x0craft-logo-light.png',
  bannerMode: 'default-light',
};

export const THEMES: ThemeDefinition[] = [
  {
    id: 'obsidian-dark',
    label: 'Obsidian Dark',
    mode: 'dark',
    swatch: '#C084FC',
    canvasHex: '#060608',
    cardHex: '#111116',
    secondaryHex: '#1B1B22',
    borderHex: '#32323E',
    foregroundHex: '#E6E6EE',
    mutedForegroundHex: '#A2A2B2',
    primaryHex: '#7C3AED',
    primaryTextHex: '#FFFFFF',
    accentPurple: '#C084FC',
    accentOrange: '#FB923C',
    accentPink: '#F472B6',
    accentEmerald: '#34D399',
    assets: DEFAULT_DARK_ASSETS,
    summary: 'Black, dark grey, and brushed silver-graphite palette with purple, orange, and pink accents.',
  },
  {
    id: 'silver-light',
    label: 'Silver Light',
    mode: 'light',
    swatch: '#5B21B6',
    canvasHex: '#F6F6F9',
    cardHex: '#FFFFFF',
    secondaryHex: '#EAEAEF',
    borderHex: '#D4D4DF',
    foregroundHex: '#101016',
    mutedForegroundHex: '#52525E',
    primaryHex: '#6D28D9',
    primaryTextHex: '#FFFFFF',
    accentPurple: '#5B21B6',
    accentOrange: '#9A3412',
    accentPink: '#9D174D',
    accentEmerald: '#047857',
    assets: DEFAULT_LIGHT_ASSETS,
    summary: 'Crisp cool-silver light theme with deep ink contrast and AA+ purple, orange, and rose accents.',
  },
  {
    id: 'graphite-ember',
    label: 'Carbon Ember',
    mode: 'dark',
    swatch: '#FB923C',
    canvasHex: '#090A0C',
    cardHex: '#121418',
    secondaryHex: '#1B1E24',
    borderHex: '#2E333E',
    foregroundHex: '#E5E7EC',
    mutedForegroundHex: '#9DA3B0',
    primaryHex: '#C2410C',
    primaryTextHex: '#FFFFFF',
    accentPurple: '#C4B5FD',
    accentOrange: '#FB923C',
    accentPink: '#F472B6',
    accentEmerald: '#34D399',
    assets: DEFAULT_DARK_ASSETS,
    summary: 'Smoked steel-carbon surfaces paired with ember-orange primaries and cool silver typography.',
  },
  {
    id: 'amethyst-slate',
    label: 'Nocturne Plum',
    mode: 'dark',
    swatch: '#F472B6',
    canvasHex: '#0B0810',
    cardHex: '#14101D',
    secondaryHex: '#1E182B',
    borderHex: '#352C4C',
    foregroundHex: '#F0ECF8',
    mutedForegroundHex: '#ADA5C2',
    primaryHex: '#7C3AED',
    primaryTextHex: '#FFFFFF',
    accentPurple: '#C4B5FD',
    accentOrange: '#FB923C',
    accentPink: '#F472B6',
    accentEmerald: '#34D399',
    assets: DEFAULT_DARK_ASSETS,
    summary: 'Deep obsidian-plum surfaces with lilac-silver ink and rose-purple accent hierarchy.',
  },
  {
    id: 'black-mage',
    label: 'Black Mage HD-2D',
    mode: 'dark',
    swatch: '#A78BFA',
    canvasHex: '#0E0A18',
    cardHex: '#140F22',
    secondaryHex: '#1E1730',
    borderHex: '#7A63A8',
    foregroundHex: '#F2EEF9',
    mutedForegroundHex: '#B6AEC8',
    primaryHex: '#6D28D9',
    primaryTextHex: '#FAF8FF',
    accentPurple: '#C4B5FD',
    accentOrange: '#FB923C',
    accentPink: '#F472B6',
    accentEmerald: '#34D399',
    assets: {
      portrait: '/assets/mage/x0craft-black-mage-standing.webp',
      portraitFallback: '/assets/mage/x0craft-black-mage-standing.png',
      portraitAlt: 'x0craft Black Mage standing portrait',
      avatar: '/assets/mage/avatar-black-mage.webp',
      avatarFallback: '/assets/mage/avatar-black-mage.png',
      avatarAlt: 'x0craft Black Mage avatar',
      banner: '/assets/mage/x0craft-banner-black-mage.webp',
      bannerFallback: '/assets/mage/x0craft-banner-black-mage.png',
      bannerMode: 'scene-right',
    },
    summary: 'Dark arcane HD-2D RPG skin with 9-slice obsidian windows, carved basalt header/footer, and twilight library dioramas.',
  },
  {
    id: 'white-mage',
    label: 'White Mage HD-2D',
    mode: 'light',
    swatch: '#BE123C',
    canvasHex: '#F4EFE4',
    cardHex: '#FAF7F0',
    secondaryHex: '#ECE5D5',
    borderHex: '#9E7428',
    foregroundHex: '#1A1420',
    mutedForegroundHex: '#52485C',
    primaryHex: '#9D174D',
    primaryTextHex: '#FFFFFF',
    accentPurple: '#5B21B6',
    accentOrange: '#9A3412',
    accentPink: '#9D174D',
    accentEmerald: '#065F46',
    assets: {
      portrait: '/assets/mage/x0craft-white-mage-standing.webp',
      portraitFallback: '/assets/mage/x0craft-white-mage-standing.png',
      portraitAlt: 'x0craft White Mage standing portrait',
      avatar: '/assets/mage/avatar-white-mage.webp',
      avatarFallback: '/assets/mage/avatar-white-mage.png',
      avatarAlt: 'x0craft White Mage avatar',
      banner: '/assets/mage/x0craft-banner-white-mage.webp',
      bannerFallback: '/assets/mage/x0craft-banner-white-mage.png',
      bannerMode: 'scene-right',
    },
    summary: 'Sunlit sanctuary HD-2D light RPG skin with crimson-trimmed ivory tiles, antique gold 9-slice frames, and abbey dioramas.',
  },
  {
    id: 'christmas',
    label: 'Christmas',
    mode: 'dark',
    swatch: '#DC2626',
    canvasHex: '#07110D',
    cardHex: '#0E1B15',
    secondaryHex: '#152820',
    borderHex: '#254034',
    foregroundHex: '#F4F7F5',
    mutedForegroundHex: '#A8BCB2',
    primaryHex: '#B91C1C',
    primaryTextHex: '#FFFFFF',
    accentPurple: '#C4B5FD',
    accentOrange: '#FBBF24',
    accentPink: '#FB7185',
    accentEmerald: '#4ADE80',
    assets: {
      portrait: '/assets/christmas/x0craft-christmas-standing.webp',
      portraitFallback: '/assets/christmas/x0craft-christmas-standing.png',
      portraitAlt: 'x0craft winter holiday standing portrait',
      avatar: '/assets/christmas/avatar-christmas.webp',
      avatarFallback: '/assets/christmas/avatar-christmas.png',
      avatarAlt: 'x0craft winter holiday avatar',
      banner: '/assets/christmas/x0craft-banner-christmas.webp',
      bannerFallback: '/assets/christmas/x0craft-banner-christmas.png',
      bannerMode: 'scene-right',
    },
    summary: 'Current seasonal default: deep evergreen winter night with holly crimson accents, animated falling snow, header holiday lights, and snow-capped branding.',
  },
];

export const THEME_MAP: Record<ThemeId, ThemeDefinition> = Object.fromEntries(
  THEMES.map((theme) => [theme.id, theme])
) as Record<ThemeId, ThemeDefinition>;

export function isThemeId(value: string | null | undefined): value is ThemeId {
  return Boolean(value && Object.prototype.hasOwnProperty.call(THEME_MAP, value));
}

export function getThemeById(id?: string | null): ThemeDefinition {
  return isThemeId(id) ? THEME_MAP[id] : THEME_MAP[DEFAULT_THEME_ID];
}
