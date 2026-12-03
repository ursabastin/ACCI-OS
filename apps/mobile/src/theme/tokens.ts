import { Platform, type TextStyle, type ViewStyle } from 'react-native';

export const COLORS = {
  canvas: '#F6F4EF',
  rail: '#EFECE4',
  surface: '#FFFFFF',
  subtleSurface: '#FAF8F4',
  border: '#E6E1D6',
  borderMuted: '#EFECE4',

  ink: '#1C1917',
  inkBody: '#292524',
  inkSecondary: '#57534E',
  inkMuted: '#78716C',
  inkSubtle: '#8A8279',

  moss: '#2D4F38',
  mossPressed: '#223D2B',
  mossBg: '#EBF2ED',
  mossBorder: '#C7DBC9',

  clay: '#B2542D',
  clayBg: '#FAEDE7',
  clayBorder: '#F0CFC0',

  ochre: '#9A6B16',
  ochreBg: '#FBF4E4',
  ochreBorder: '#ECD6A3',

  slate: '#365369',
  slateBg: '#EDF3F7',
  slateBorder: '#D1E0EA',

  brick: '#9E332C',
  brickBg: '#FBECEB',
  brickBorder: '#F0CECC',
} as const;

export const RADIUS = {
  sm: 8,
  md: 12,
  lg: 16,
  xl: 20,
  pill: 999,
} as const;

export const CARD_SHADOW: ViewStyle = Platform.select({
  ios: {
    shadowColor: '#1C1917',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 3,
  },
  android: {
    elevation: 1,
  },
  default: {
    boxShadow: '0 1px 2px rgba(28, 25, 23, 0.05)',
  } as ViewStyle,
}) as ViewStyle;

export const TABULAR_NUMS: TextStyle = {
  fontVariant: ['tabular-nums'],
};
