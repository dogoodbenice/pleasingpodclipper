export interface WordToken {
  id: string;
  word: string;
  start: number;
  end: number;
  bold?: boolean;
  color?: string | null;
  type?: 'word' | 'image';
  imageUrl?: string;
  effect?: 'none' | 'wave';
  waveVariant?: number;
}

export interface CaptionSegment {
  id: string;
  start: number;
  end: number;
  text: string;
  words: WordToken[];
}

export interface OverlayAsset {
  id: string;
  url: string;
  start: number;
  end: number;
  x: number;
  y: number;
  scale: number;
}

export interface VisualSettings {
  aspectRatio: '1:1' | '9:16' | '16:9';
  backgroundType: 'solid' | 'gradient' | 'radial';
  backgroundColor: string;
  gradientSecondaryColor?: string;
  podcastTitle: string;
  podcastTitleColor: string;
  episodeTitle: string;
  episodeTitleColor: string;
  logoUrl: string | null;
  ctaText: string;
  ctaBgColor: string;
  ctaTextColor: string;
  visualizerStyle: 'minimal_dot' | 'waveform_bars';
  captionAnimation: 'karaoke' | 'hormozi';
  visualizerColor: string;
  fontFamily: string;
  fontSize: number;
  activeWordColor: string;
  inactiveWordColor: string;
  highlightStyle?: 'color' | 'pill' | 'pop' | 'underline';
  highlightBgColor?: string;
}

export interface ClipRange {
  start: number;
  end: number;
}

export interface ProjectDraft {
  id?: string;
  name: string;
  created_at?: string;
  updated_at?: string;
  audio_filename: string;
  audio_path: string;
  audio_duration: number;
  waveform_peaks: number[];
  clip_range: ClipRange;
  visuals: VisualSettings;
  caption_segments: CaptionSegment[];
  overlays?: OverlayAsset[];
}

export interface ProjectSummary {
  id: string;
  name: string;
  created_at: string;
  updated_at: string;
  audio_filename: string;
  audio_duration: number;
  clip_range: ClipRange;
  aspect_ratio: string;
  podcast_title: string;
  episode_title: string;
}

export interface MegaphonePlacement {
  enabled: boolean;
  x: number;
  y: number;
  scale: number;
  angle: number;
}

export interface EmojiOverlay {
  id: string;
  emoji: string;
  x: number;
  y: number;
  scale: number;
  angle: number;
  enabled: boolean;
  shadow_enabled?: boolean;
  shadow_opacity?: number;
  widescreen?: {
    x?: number;
    y?: number;
    scale?: number;
    angle?: number;
  };
}

export interface ThumbnailConfig {
  id: string;
  name: string;
  sizes: string[];
  format: 'png' | 'jpg' | 'webp';
  quality: number;
  safe_margin: number;
  background: {
    color_left: string;
    color_right: string;
    angle: number;
  };
  header: {
    enabled: boolean;
    text: string;
    color: string;
    font: string;
    scale: number;
    tracking: number;
    y: number;
    arc: number;
    wave_amplitude?: number;
    wave_frequency?: number;
    wave_phase?: number;
    tilt_deg?: number;
    shear_x?: number;
    shadow_enabled?: boolean;
    shadow_opacity: number;
  };
  hero: {
    enabled: boolean;
    style: 'hero' | 'stacked_wave';
    lines: string[];
    line_scales: number[];
    line_offsets_x: number[];
    line_gap: number;
    aspect_y: number;
    color: string;
    font: string;
    scale: number;
    tracking: number;
    shear_x: number;
    tilt_deg: number;
    arc?: number;
    wave_amplitude: number;
    wave_frequency: number;
    wave_phase: number;
    repeat_count: number;
    y: number;
    shadow_enabled?: boolean;
    shadow_opacity: number;
  };
  megaphones: {
    enabled: boolean;
    color: string;
    outline_color: string;
    accent_color: string;
    shadow_enabled?: boolean;
    shadow_opacity?: number;
    left: MegaphonePlacement;
    right: MegaphonePlacement;
  };
  yeahhh_meter: {
    enabled: boolean;
    score: number;
    needle_angle: number | null;
    left_label: string;
    right_label: string;
    caption_lines: string[];
    sticker_color: string;
    border_color: string;
    text_color: string;
    needle_color: string;
    segments: string[];
    x: number;
    y: number;
    scale: number;
    angle: number;
    shadow_enabled?: boolean;
    shadow_opacity?: number;
  };
  sticker: {
    enabled: boolean;
    lines: string[];
    fill_color: string;
    border_color: string;
    outer_border_color: string;
    text_color: string;
    font: string;
    x: number;
    y: number;
    scale: number;
    angle: number;
    shadow_enabled?: boolean;
    shadow_opacity?: number;
  };
  emojis?: EmojiOverlay[];
  emoji_shadow_enabled?: boolean;
  emoji_shadow_opacity?: number;
  footer: {
    enabled: boolean;
    text: string;
    color: string;
    font: string;
    scale: number;
    tracking: number;
    y: number;
    allow_wrap?: boolean;
    arc?: number;
    wave_amplitude?: number;
    wave_frequency?: number;
    wave_phase?: number;
    tilt_deg?: number;
    shear_x?: number;
    shadow_enabled?: boolean;
    shadow_opacity: number;
  };
  layout_overrides?: Record<string, any>;
}

export interface ThumbnailPresetSummary {
  id: string;
  name: string;
  sizes: string[];
  hero_style: string;
}

export interface ThumbnailExportResult {
  status: string;
  files: { filename: string; url: string; size_bytes: number }[];
}
