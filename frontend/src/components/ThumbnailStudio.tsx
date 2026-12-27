import React, { useEffect, useState, useRef, useCallback } from 'react';
import {
  Download,
  Save,
  Copy,
  Trash2,
  RotateCcw,
  Square,
  Monitor,
  Maximize2,
  Eye,
  RefreshCw,
  CheckCircle2,
  Megaphone,
  Gauge,
  Tag,
  Type,
  Palette,
  Smile,
  Plus,
  Layers,
  AlertCircle,
} from 'lucide-react';
import { EmojiOverlay, MegaphonePlacement, ThumbnailConfig, ThumbnailPresetSummary } from '../types';
import {
  getThumbnailPresets,
  getThumbnailPreset,
  saveThumbnailPreset,
  deleteThumbnailPreset,
  fetchThumbnailPreview,
  exportThumbnails,
} from '../api';

const SIZE_OPTIONS = [
  { id: 'square_1080', label: '1080×1080', sub: 'Square', icon: Square },
  { id: 'square_2048', label: '2048×2048', sub: 'Hi-Res', icon: Maximize2 },
  { id: 'widescreen_1920', label: '1920×1080', sub: 'Widescreen', icon: Monitor },
] as const;

const FONT_OPTIONS = [
  'Arial Black',
  'Avenir Next Heavy',
  'Avenir Next Heavy Italic',
  'Helvetica Neue Condensed Black',
  'Helvetica Neue Bold',
  'Futura ExtraBold',
  'Impact',
  'DIN Condensed',
];

const QUICK_EMOJIS = ['🔥', '🤯', '👀', '🎤', '😂', '👍', '👎', '💯', '⚡', '🎉'];

const FALLBACK_CONFIG: ThumbnailConfig = {
  id: 'agree_to_disagree',
  name: 'Agree to Disagree — Listener Special',
  sizes: ['square_1080', 'square_2048', 'widescreen_1920'],
  format: 'png',
  quality: 95,
  safe_margin: 0.06,
  background: { color_left: '#FF8C00', color_right: '#FFE600', angle: 0 },
  header: {
    enabled: true,
    text: 'AGREEABLY PRESENTS',
    color: '#FFFFFF',
    font: 'Arial Black',
    scale: 1.0,
    tracking: 0.03,
    y: 0.115,
    arc: 0.01,
    wave_amplitude: 0.0,
    wave_frequency: 1.5,
    wave_phase: 0.0,
    tilt_deg: 0.0,
    shear_x: 0.0,
    shadow_enabled: true,
    shadow_opacity: 0.16,
  },
  hero: {
    enabled: true,
    style: 'hero',
    lines: ['AGREE', 'TO', 'DISAGREE'],
    line_scales: [0.88, 0.72, 1.0],
    line_offsets_x: [0.0, -0.015, 0.0],
    line_gap: 0.16,
    aspect_y: 1.1,
    color: '#FFFFFF',
    font: 'Arial Black',
    scale: 0.96,
    tracking: -0.015,
    shear_x: 0.04,
    tilt_deg: 4.0,
    arc: 0.0,
    wave_amplitude: 0.013,
    wave_frequency: 1.25,
    wave_phase: 0.2,
    repeat_count: 5,
    y: 0.49,
    shadow_enabled: true,
    shadow_opacity: 0.18,
  },
  megaphones: {
    enabled: true,
    color: '#FFFFFF',
    outline_color: '#EE7B14',
    accent_color: '#E67212',
    shadow_enabled: true,
    shadow_opacity: 0.14,
    left: { enabled: true, x: 0.125, y: 0.332, scale: 0.165, angle: 18.0 },
    right: { enabled: true, x: 0.87, y: 0.405, scale: 0.172, angle: -22.0 },
  },
  yeahhh_meter: {
    enabled: true,
    score: 60,
    needle_angle: null,
    left_label: 'YES',
    right_label: 'NO',
    caption_lines: ['YEAHHH METER', 'APPROVED'],
    sticker_color: '#FBF3E0',
    border_color: '#2F2C27',
    text_color: '#22201D',
    needle_color: '#2A2825',
    segments: ['#3E8E4C', '#CFC42E', '#F0A124', '#D93A2B'],
    x: 0.258,
    y: 0.476,
    scale: 0.166,
    angle: 11.0,
    shadow_enabled: true,
    shadow_opacity: 0.22,
  },
  sticker: {
    enabled: true,
    lines: ['LISTENER', 'HOT TAKES', 'YOUR OPINIONS'],
    fill_color: '#DD5226',
    border_color: '#FBF5E8',
    outer_border_color: '#C9431C',
    text_color: '#FFFFFF',
    font: 'Arial Black',
    x: 0.715,
    y: 0.772,
    scale: 0.305,
    angle: 10.5,
    shadow_enabled: true,
    shadow_opacity: 0.24,
  },
  emojis: [],
  emoji_shadow_enabled: true,
  emoji_shadow_opacity: 0.18,
  footer: {
    enabled: true,
    text: 'SEND YOUR TAKES • HELLO@AGREEABLYPODCAST.COM',
    color: '#FFFFFF',
    font: 'Arial Black',
    scale: 1.0,
    tracking: 0.02,
    y: 0.935,
    allow_wrap: false,
    arc: 0.0,
    wave_amplitude: 0.0,
    wave_frequency: 1.5,
    wave_phase: 0.0,
    tilt_deg: 0.0,
    shear_x: 0.0,
    shadow_enabled: true,
    shadow_opacity: 0.26,
  },
};

function slugifyPresetId(raw: string): string {
  return raw
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9_-]+/g, '_')
    .replace(/^[_-]+|[_-]+$/g, '') || 'custom_preset';
}

const SliderControl: React.FC<{
  label: string;
  value: number;
  min: number;
  max: number;
  step: number;
  display?: string;
  onChange: (val: number) => void;
}> = ({ label, value, min, max, step, display, onChange }) => (
  <label className="space-y-0.5 block">
    <div className="flex justify-between text-[10px] text-slate-400">
      <span>{label}</span>
      <span className="tabular-nums text-slate-300">{display ?? value.toFixed(2)}</span>
    </div>
    <input
      type="range"
      min={min}
      max={max}
      step={step}
      value={value}
      onChange={(e) => onChange(parseFloat(e.target.value))}
      className="w-full accent-amber-400 h-1.5"
    />
  </label>
);

const ColorSwatch: React.FC<{
  label: string;
  value: string;
  onChange: (hex: string) => void;
}> = ({ label, value, onChange }) => (
  <label className="flex items-center space-x-2 bg-slate-900 border border-slate-800 rounded-lg px-2 py-1 cursor-pointer">
    <input
      type="color"
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="w-5 h-5 rounded border-none cursor-pointer bg-transparent shrink-0"
    />
    <span className="text-[10px] text-slate-300 truncate">{label}</span>
  </label>
);

const XYInputs: React.FC<{
  x: number;
  y: number;
  onChange: (patch: { x?: number; y?: number }) => void;
}> = ({ x, y, onChange }) => (
  <div className="grid grid-cols-2 gap-2">
    <label className="flex items-center justify-between bg-slate-900 border border-slate-800 rounded-lg px-2 py-1">
      <span className="text-[10px] text-slate-400 font-semibold">X</span>
      <input
        type="number"
        min={0}
        max={1}
        step={0.01}
        value={Number(x.toFixed(3))}
        onChange={(e) => {
          const v = parseFloat(e.target.value);
          if (!Number.isNaN(v)) onChange({ x: Math.max(0, Math.min(1, v)) });
        }}
        className="w-16 bg-transparent text-right text-[11px] text-slate-200 focus:outline-none tabular-nums"
      />
    </label>
    <label className="flex items-center justify-between bg-slate-900 border border-slate-800 rounded-lg px-2 py-1">
      <span className="text-[10px] text-slate-400 font-semibold">Y</span>
      <input
        type="number"
        min={0}
        max={1}
        step={0.01}
        value={Number(y.toFixed(3))}
        onChange={(e) => {
          const v = parseFloat(e.target.value);
          if (!Number.isNaN(v)) onChange({ y: Math.max(0, Math.min(1, v)) });
        }}
        className="w-16 bg-transparent text-right text-[11px] text-slate-200 focus:outline-none tabular-nums"
      />
    </label>
  </div>
);

const ShadowRow: React.FC<{
  enabled: boolean;
  opacity: number;
  onChange: (patch: { shadow_enabled?: boolean; shadow_opacity?: number }) => void;
}> = ({ enabled, opacity, onChange }) => (
  <div className="flex items-center gap-2 pt-1">
    <label className="flex items-center space-x-1.5 text-[10px] text-slate-400 cursor-pointer shrink-0">
      <input
        type="checkbox"
        checked={enabled}
        onChange={(e) => onChange({ shadow_enabled: e.target.checked })}
      />
      <span>Shadow</span>
    </label>
    <input
      type="range"
      min={0}
      max={0.6}
      step={0.02}
      disabled={!enabled}
      value={opacity}
      onChange={(e) => onChange({ shadow_opacity: parseFloat(e.target.value) })}
      className="flex-1 accent-amber-400 h-1.5 disabled:opacity-30"
    />
    <span className="text-[10px] text-slate-400 w-7 text-right tabular-nums">
      {enabled ? `${Math.round(opacity * 100)}%` : 'Off'}
    </span>
  </div>
);

const WaveControls: React.FC<{
  waveAmplitude: number;
  waveFrequency: number;
  wavePhase: number;
  arc: number;
  tiltDeg: number;
  shearX?: number;
  onChange: (patch: Record<string, number>) => void;
}> = ({ waveAmplitude, waveFrequency, wavePhase, arc, tiltDeg, shearX, onChange }) => (
  <div className="grid grid-cols-2 gap-x-3 gap-y-1.5 bg-slate-900/50 border border-slate-800/80 rounded-lg p-2">
    <SliderControl
      label="Wave"
      value={waveAmplitude}
      min={0}
      max={0.045}
      step={0.001}
      display={`${(waveAmplitude * 1000).toFixed(0)}`}
      onChange={(v) => onChange({ wave_amplitude: v })}
    />
    <SliderControl
      label="Freq"
      value={waveFrequency}
      min={0.25}
      max={4.0}
      step={0.05}
      display={`${waveFrequency.toFixed(2)}×`}
      onChange={(v) => onChange({ wave_frequency: v })}
    />
    <SliderControl
      label="Phase"
      value={wavePhase}
      min={-3.14}
      max={3.14}
      step={0.05}
      display={`${wavePhase.toFixed(2)}`}
      onChange={(v) => onChange({ wave_phase: v })}
    />
    <SliderControl
      label="Arc"
      value={arc}
      min={-0.04}
      max={0.04}
      step={0.001}
      display={`${(arc * 1000).toFixed(0)}`}
      onChange={(v) => onChange({ arc: v })}
    />
    <SliderControl
      label="Tilt (°)"
      value={tiltDeg}
      min={-15}
      max={15}
      step={0.5}
      display={`${tiltDeg.toFixed(1)}°`}
      onChange={(v) => onChange({ tilt_deg: v })}
    />
    {shearX !== undefined && (
      <SliderControl
        label="Slant"
        value={shearX}
        min={-0.25}
        max={0.25}
        step={0.01}
        display={`${shearX.toFixed(2)}`}
        onChange={(v) => onChange({ shear_x: v })}
      />
    )}
  </div>
);

export const ThumbnailStudio: React.FC = () => {
  const [presets, setPresets] = useState<ThumbnailPresetSummary[]>([]);
  const [selectedPresetId, setSelectedPresetId] = useState<string>('agree_to_disagree');
  const [config, setConfig] = useState<ThumbnailConfig>(FALLBACK_CONFIG);
  const [activeSize, setActiveSize] = useState<string>('square_1080');
  const [showSafeMargins, setShowSafeMargins] = useState<boolean>(false);
  const [customEmoji, setCustomEmoji] = useState<string>('🔥');
  const [footerClamped, setFooterClamped] = useState<boolean>(false);

  // Preset Save As inline state
  const [isSaveAsOpen, setIsSaveAsOpen] = useState<boolean>(false);
  const [saveAsName, setSaveAsName] = useState<string>('');

  // Export options
  const [exportFormat, setExportFormat] = useState<'png' | 'jpg' | 'webp'>('png');
  const [exportQuality, setExportQuality] = useState<number>(95);
  const [exportPrefix, setExportPrefix] = useState<string>('');

  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isRenderingPreview, setIsRenderingPreview] = useState<boolean>(false);
  const [isExporting, setIsExporting] = useState<boolean>(false);
  const [exportedFiles, setExportedFiles] = useState<{ filename: string; url: string; size_bytes: number }[]>([]);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const previewUrlRef = useRef<string | null>(null);
  const requestSeqRef = useRef<number>(0);

  const isWidescreen = activeSize === 'widescreen_1920';

  const refreshPresetList = useCallback(async () => {
    const list = await getThumbnailPresets();
    setPresets(list);
    return list;
  }, []);

  // Load presets on mount
  useEffect(() => {
    (async () => {
      try {
        const list = await refreshPresetList();
        if (list.length > 0) {
          const initialId = list[0].id;
          setSelectedPresetId(initialId);
          const presetCfg = await getThumbnailPreset(initialId);
          setConfig(presetCfg);
          setExportFormat(presetCfg.format || 'png');
          setExportQuality(presetCfg.quality ?? 95);
        }
      } catch (err) {
        console.error('Failed to load thumbnail presets:', err);
      }
    })();
  }, [refreshPresetList]);

  // Debounced live preview rendered directly at preview scale by the backend
  useEffect(() => {
    const seq = ++requestSeqRef.current;
    const timer = setTimeout(async () => {
      setIsRenderingPreview(true);
      setErrorMessage(null);
      try {
        const scale = activeSize === 'square_2048' ? 0.35 : activeSize === 'widescreen_1920' ? 0.5 : 0.65;
        const { blob, footerClamped: clamped } = await fetchThumbnailPreview(
          config,
          activeSize,
          showSafeMargins,
          scale
        );
        if (seq !== requestSeqRef.current) return;
        setFooterClamped(clamped);
        const nextUrl = URL.createObjectURL(blob);
        if (previewUrlRef.current) {
          URL.revokeObjectURL(previewUrlRef.current);
        }
        previewUrlRef.current = nextUrl;
        setPreviewUrl(nextUrl);
      } catch (err) {
        if (seq === requestSeqRef.current) {
          setErrorMessage(String(err));
        }
      } finally {
        if (seq === requestSeqRef.current) {
          setIsRenderingPreview(false);
        }
      }
    }, 180);

    return () => clearTimeout(timer);
  }, [config, activeSize, showSafeMargins]);

  useEffect(() => {
    return () => {
      if (previewUrlRef.current) URL.revokeObjectURL(previewUrlRef.current);
    };
  }, []);

  const flashStatus = useCallback((msg: string) => {
    setStatusMessage(msg);
    setTimeout(() => setStatusMessage((prev) => (prev === msg ? null : prev)), 3000);
  }, []);

  const handleLoadPreset = async (id: string) => {
    setSelectedPresetId(id);
    try {
      const presetCfg = await getThumbnailPreset(id);
      setConfig(presetCfg);
      setExportFormat(presetCfg.format || 'png');
      setExportQuality(presetCfg.quality ?? 95);
      flashStatus(`Loaded "${presetCfg.name}"`);
    } catch (err) {
      setErrorMessage(String(err));
    }
  };

  const handleSavePreset = async () => {
    try {
      const res = await saveThumbnailPreset({ ...config, format: exportFormat, quality: exportQuality });
      setSelectedPresetId(res.id);
      setConfig(res.config);
      await refreshPresetList();
      flashStatus(`Saved "${res.id}"`);
    } catch (err) {
      setErrorMessage(String(err));
    }
  };

  const handleSaveAsSubmit = async () => {
    const trimmed = saveAsName.trim();
    if (!trimmed) return;
    const newId = slugifyPresetId(trimmed);
    try {
      const res = await saveThumbnailPreset({
        ...config,
        id: newId,
        name: trimmed,
        format: exportFormat,
        quality: exportQuality,
      });
      setSelectedPresetId(res.id);
      setConfig(res.config);
      setIsSaveAsOpen(false);
      setSaveAsName('');
      await refreshPresetList();
      flashStatus(`Created preset "${res.name}"`);
    } catch (err) {
      setErrorMessage(String(err));
    }
  };

  const handleDuplicatePreset = async () => {
    const copyName = `${config.name} (Copy)`;
    const copyId = slugifyPresetId(`${config.id}_${Date.now().toString(36).slice(-4)}`);
    try {
      const res = await saveThumbnailPreset({
        ...config,
        id: copyId,
        name: copyName,
        format: exportFormat,
        quality: exportQuality,
      });
      setSelectedPresetId(res.id);
      setConfig(res.config);
      await refreshPresetList();
      flashStatus(`Duplicated as "${res.id}"`);
    } catch (err) {
      setErrorMessage(String(err));
    }
  };

  const handleDeletePreset = async () => {
    if (presets.length <= 1) return;
    try {
      await deleteThumbnailPreset(selectedPresetId);
      const list = await refreshPresetList();
      if (list.length > 0) {
        await handleLoadPreset(list[0].id);
      }
      flashStatus(`Deleted preset "${selectedPresetId}"`);
    } catch (err) {
      setErrorMessage(String(err));
    }
  };

  const handleResetDefaults = () => {
    setConfig({
      ...JSON.parse(JSON.stringify(FALLBACK_CONFIG)),
      id: config.id,
      name: config.name,
    });
    setExportFormat('png');
    setExportQuality(95);
    flashStatus('Reset to default Option 2 layout');
  };

  const handleExport = async (sizes: string[]) => {
    setIsExporting(true);
    setErrorMessage(null);
    try {
      const res = await exportThumbnails(
        config,
        sizes,
        exportFormat,
        exportPrefix.trim() || undefined,
        exportQuality
      );
      setExportedFiles(res.files);
      flashStatus(`Exported ${res.files.length} image${res.files.length === 1 ? '' : 's'}`);
    } catch (err) {
      setErrorMessage(String(err));
    } finally {
      setIsExporting(false);
    }
  };

  const updateSection = <K extends keyof ThumbnailConfig>(
    section: K,
    patch: Partial<ThumbnailConfig[K]>
  ) => {
    setConfig((prev) => ({
      ...prev,
      [section]: { ...(prev[section] as object), ...(patch as object) },
    }));
  };

  const getLayoutValue = <T,>(section: string, key: string, fallback: T): T => {
    if (isWidescreen) {
      const wVal = config.layout_overrides?.widescreen?.[section]?.[key];
      if (wVal !== undefined) return wVal as T;
    }
    const baseSection = (config as unknown as Record<string, Record<string, unknown>>)[section];
    const bVal = baseSection?.[key];
    return (bVal !== undefined ? bVal : fallback) as T;
  };

  const getMegaphonePlacement = (side: 'left' | 'right'): MegaphonePlacement => {
    const base = config.megaphones[side];
    if (!isWidescreen) return base;
    const ov = config.layout_overrides?.widescreen?.megaphones?.[side];
    return ov ? { ...base, ...ov } : base;
  };

  const updateLayoutPatch = (section: string, patch: Record<string, unknown>) => {
    setConfig((prev) => {
      if (isWidescreen) {
        const prevOverrides = prev.layout_overrides || {};
        const prevWide = prevOverrides.widescreen || {};
        return {
          ...prev,
          layout_overrides: {
            ...prevOverrides,
            widescreen: {
              ...prevWide,
              [section]: { ...(prevWide[section] || {}), ...patch },
            },
          },
        };
      }
      return {
        ...prev,
        [section]: { ...((prev as unknown as Record<string, object>)[section] || {}), ...patch },
      };
    });
  };

  const updateMegaphonePlacement = (side: 'left' | 'right', patch: Partial<MegaphonePlacement>) => {
    setConfig((prev) => {
      if (isWidescreen) {
        const prevOverrides = prev.layout_overrides || {};
        const prevWide = prevOverrides.widescreen || {};
        const prevWideMegas = prevWide.megaphones || {};
        return {
          ...prev,
          layout_overrides: {
            ...prevOverrides,
            widescreen: {
              ...prevWide,
              megaphones: {
                ...prevWideMegas,
                [side]: { ...(prevWideMegas[side] || {}), ...patch },
              },
            },
          },
        };
      }
      return {
        ...prev,
        megaphones: {
          ...prev.megaphones,
          [side]: { ...prev.megaphones[side], ...patch },
        },
      };
    });
  };

  const getEmojiEffective = (em: EmojiOverlay) => {
    if (isWidescreen && em.widescreen) {
      return {
        x: em.widescreen.x ?? em.x,
        y: em.widescreen.y ?? em.y,
        scale: em.widescreen.scale ?? em.scale,
        angle: em.widescreen.angle ?? em.angle,
      };
    }
    return { x: em.x, y: em.y, scale: em.scale, angle: em.angle };
  };

  const updateEmojiPlacement = (id: string, patch: { x?: number; y?: number; scale?: number; angle?: number }) => {
    setConfig((prev) => ({
      ...prev,
      emojis: (prev.emojis || []).map((em) => {
        if (em.id !== id) return em;
        if (isWidescreen) {
          return {
            ...em,
            widescreen: { ...(em.widescreen || {}), ...patch },
          };
        }
        return { ...em, ...patch };
      }),
    }));
  };

  const addEmoji = (char: string) => {
    const trimmed = char.trim();
    if (!trimmed) return;
    const nextItem: EmojiOverlay = {
      id: `em_${Date.now()}_${Math.random().toString(36).slice(2, 6)}`,
      emoji: trimmed,
      x: 0.5,
      y: 0.22,
      scale: 0.12,
      angle: 0,
      enabled: true,
    };
    setConfig((prev) => ({
      ...prev,
      emojis: [...(prev.emojis || []), nextItem],
    }));
  };

  const updateEmoji = (id: string, patch: Partial<EmojiOverlay>) => {
    setConfig((prev) => ({
      ...prev,
      emojis: (prev.emojis || []).map((em) => (em.id === id ? { ...em, ...patch } : em)),
    }));
  };

  const removeEmoji = (id: string) => {
    setConfig((prev) => ({
      ...prev,
      emojis: (prev.emojis || []).filter((em) => em.id !== id),
    }));
  };

  const updateHeroLineArray = (key: 'line_scales' | 'line_offsets_x', idx: number, val: number) => {
    setConfig((prev) => {
      const len = Math.max(prev.hero.lines.length, idx + 1);
      const fallbackVal = key === 'line_scales' ? 1.0 : 0.0;
      const arr = Array.from({ length: len }, (_, i) =>
        prev.hero[key]?.[i] !== undefined ? prev.hero[key][i] : fallbackVal
      );
      arr[idx] = val;
      return { ...prev, hero: { ...prev.hero, [key]: arr } };
    });
  };

  const updateMeterSegment = (idx: number, hex: string) => {
    setConfig((prev) => {
      const segs = [...(prev.yeahhh_meter.segments || ['#3E8E4C', '#CFC42E', '#F0A124', '#D93A2B'])];
      segs[idx] = hex;
      return { ...prev, yeahhh_meter: { ...prev.yeahhh_meter, segments: segs } };
    });
  };

  const allTextShadowsOn =
    (config.header.shadow_enabled ?? true) &&
    (config.hero.shadow_enabled ?? true) &&
    (config.footer.shadow_enabled ?? true);

  const allImageShadowsOn =
    (config.megaphones.shadow_enabled ?? true) &&
    (config.yeahhh_meter.shadow_enabled ?? true) &&
    (config.sticker.shadow_enabled ?? true) &&
    (config.emoji_shadow_enabled ?? true);

  const toggleAllTextShadows = (enabled: boolean) => {
    setConfig((prev) => ({
      ...prev,
      header: { ...prev.header, shadow_enabled: enabled },
      hero: { ...prev.hero, shadow_enabled: enabled },
      footer: { ...prev.footer, shadow_enabled: enabled },
    }));
  };

  const toggleAllImageShadows = (enabled: boolean) => {
    setConfig((prev) => ({
      ...prev,
      megaphones: { ...prev.megaphones, shadow_enabled: enabled },
      yeahhh_meter: { ...prev.yeahhh_meter, shadow_enabled: enabled },
      sticker: { ...prev.sticker, shadow_enabled: enabled },
      emoji_shadow_enabled: enabled,
    }));
  };

  const leftMega = getMegaphonePlacement('left');
  const rightMega = getMegaphonePlacement('right');
  const emojis = config.emojis || [];
  const heroLines = config.hero.lines.filter((ln) => ln.trim().length > 0);
  const meterSegments = config.yeahhh_meter.segments?.length
    ? config.yeahhh_meter.segments
    : ['#3E8E4C', '#CFC42E', '#F0A124', '#D93A2B'];

  return (
    <div className="flex-1 flex overflow-hidden">
      {/* Left Customization Sidebar */}
      <div className="w-[460px] border-r border-slate-800 bg-[#0d131f] overflow-y-auto p-4 space-y-5 text-xs text-slate-300 shrink-0">
        {/* Presets & Output Size */}
        <section className="space-y-2.5">
          <div className="flex items-center justify-between gap-1">
            <label className="text-slate-400 font-semibold uppercase tracking-wide text-[11px]">
              Preset
            </label>
            <div className="flex items-center gap-1">
              <button
                onClick={handleSavePreset}
                className="flex items-center space-x-1 px-2 py-1 rounded-md bg-slate-800 hover:bg-slate-700 text-[10px] text-slate-200 border border-slate-700 transition-colors"
                title="Overwrite current preset"
              >
                <Save size={11} />
                <span>Save</span>
              </button>
              <button
                onClick={() => {
                  setSaveAsName(`${config.name} v2`);
                  setIsSaveAsOpen((v) => !v);
                }}
                className="px-2 py-1 rounded-md bg-slate-800 hover:bg-slate-700 text-[10px] text-amber-300 border border-slate-700 transition-colors"
                title="Save as new preset"
              >
                Save As
              </button>
              <button
                onClick={handleDuplicatePreset}
                className="p-1 rounded-md bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 transition-colors"
                title="Duplicate preset"
              >
                <Copy size={11} />
              </button>
              <button
                onClick={handleDeletePreset}
                disabled={presets.length <= 1}
                className="p-1 rounded-md bg-slate-800 hover:bg-rose-900/50 text-slate-300 hover:text-rose-300 border border-slate-700 disabled:opacity-30 transition-colors"
                title="Delete preset"
              >
                <Trash2 size={11} />
              </button>
              <button
                onClick={handleResetDefaults}
                className="p-1 rounded-md bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 transition-colors"
                title="Reset to Option 2 defaults"
              >
                <RotateCcw size={11} />
              </button>
            </div>
          </div>

          {isSaveAsOpen && (
            <div className="flex gap-1.5 bg-slate-900 border border-amber-500/40 rounded-lg p-1.5">
              <input
                type="text"
                value={saveAsName}
                onChange={(e) => setSaveAsName(e.target.value)}
                placeholder="New preset name..."
                onKeyDown={(e) => {
                  if (e.key === 'Enter') handleSaveAsSubmit();
                  if (e.key === 'Escape') setIsSaveAsOpen(false);
                }}
                className="flex-1 bg-slate-950 border border-slate-800 rounded px-2 py-1 text-[11px] text-slate-200 focus:outline-none focus:border-amber-400"
              />
              <button
                onClick={handleSaveAsSubmit}
                className="px-2.5 py-1 rounded bg-amber-500 text-slate-950 font-bold text-[11px] hover:bg-amber-400"
              >
                Create
              </button>
            </div>
          )}

          <select
            value={selectedPresetId}
            onChange={(e) => handleLoadPreset(e.target.value)}
            className="w-full bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-2 text-slate-200 focus:outline-none focus:border-amber-400"
          >
            {presets.length === 0 ? (
              <option value="agree_to_disagree">Agree to Disagree — Listener Special</option>
            ) : (
              presets.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))
            )}
          </select>

          <div className="grid grid-cols-3 gap-2 pt-1">
            {SIZE_OPTIONS.map((opt) => {
              const Icon = opt.icon;
              const active = activeSize === opt.id;
              return (
                <button
                  key={opt.id}
                  onClick={() => setActiveSize(opt.id)}
                  className={`flex flex-col items-center justify-center p-2 rounded-xl border transition-all ${
                    active
                      ? 'bg-amber-500/15 border-amber-400 text-amber-300 font-bold'
                      : 'bg-slate-900 border-slate-800 hover:border-slate-700 text-slate-300'
                  }`}
                >
                  <Icon size={15} className="mb-1" />
                  <span className="text-[11px]">{opt.label}</span>
                  <span className="text-[10px] text-slate-500">{opt.sub}</span>
                </button>
              );
            })}
          </div>
          <p className="text-[10px] text-slate-500">
            Position &amp; size edits apply to{' '}
            <span className="text-slate-300 font-medium">{isWidescreen ? 'widescreen (16:9)' : 'square (1:1)'}</span> layout.
          </p>
        </section>

        {/* Global Drop Shadow Quick Toggles */}
        <section className="space-y-2 pt-3 border-t border-slate-800">
          <div className="flex items-center space-x-1.5 text-slate-400 font-semibold uppercase tracking-wide text-[11px]">
            <Layers size={13} className="text-amber-400" />
            <span>Drop Shadows</span>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <label className="flex items-center space-x-2 bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1.5 cursor-pointer">
              <input
                type="checkbox"
                checked={allTextShadowsOn}
                onChange={(e) => toggleAllTextShadows(e.target.checked)}
              />
              <span className="text-[11px]">All Text Shadows</span>
            </label>
            <label className="flex items-center space-x-2 bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1.5 cursor-pointer">
              <input
                type="checkbox"
                checked={allImageShadowsOn}
                onChange={(e) => toggleAllImageShadows(e.target.checked)}
              />
              <span className="text-[11px]">All Image Shadows</span>
            </label>
          </div>
        </section>

        {/* Background Gradient */}
        <section className="space-y-2.5 pt-3 border-t border-slate-800">
          <div className="flex items-center space-x-1.5 text-slate-400 font-semibold uppercase tracking-wide text-[11px]">
            <Palette size={13} className="text-amber-400" />
            <span>Background Gradient</span>
          </div>
          <div className="grid grid-cols-2 gap-2">
            <ColorSwatch
              label={`Left (${config.background.color_left})`}
              value={config.background.color_left}
              onChange={(hex) => updateSection('background', { color_left: hex })}
            />
            <ColorSwatch
              label={`Right (${config.background.color_right})`}
              value={config.background.color_right}
              onChange={(hex) => updateSection('background', { color_right: hex })}
            />
          </div>
          <SliderControl
            label="Gradient Angle (°)"
            value={config.background.angle ?? 0}
            min={-180}
            max={180}
            step={5}
            display={`${(config.background.angle ?? 0).toFixed(0)}°`}
            onChange={(v) => updateSection('background', { angle: v })}
          />
        </section>

        {/* Header */}
        <section className="space-y-2 pt-3 border-t border-slate-800">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-1.5 text-slate-400 font-semibold uppercase tracking-wide text-[11px]">
              <Type size={13} className="text-amber-400" />
              <span>Header</span>
            </div>
            <label className="flex items-center space-x-1 text-[11px] text-slate-400 cursor-pointer">
              <input
                type="checkbox"
                checked={config.header.enabled}
                onChange={(e) => updateSection('header', { enabled: e.target.checked })}
              />
              <span>Show</span>
            </label>
          </div>
          {config.header.enabled && (
            <div className="space-y-2">
              <input
                type="text"
                value={config.header.text}
                onChange={(e) => updateSection('header', { text: e.target.value })}
                className="w-full bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-amber-400"
              />
              <div className="grid grid-cols-2 gap-2">
                <select
                  value={config.header.font}
                  onChange={(e) => updateSection('header', { font: e.target.value })}
                  className="bg-slate-900 border border-slate-800 rounded-lg px-2 py-1 text-[11px] text-slate-200 focus:outline-none focus:border-amber-400"
                >
                  {FONT_OPTIONS.map((f) => (
                    <option key={f} value={f}>
                      {f}
                    </option>
                  ))}
                </select>
                <ColorSwatch
                  label="Text Color"
                  value={config.header.color}
                  onChange={(hex) => updateSection('header', { color: hex })}
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <SliderControl
                  label="Scale"
                  value={getLayoutValue('header', 'scale', 1.0)}
                  min={0.5}
                  max={1.8}
                  step={0.02}
                  display={`${getLayoutValue('header', 'scale', 1.0).toFixed(2)}×`}
                  onChange={(v) => updateLayoutPatch('header', { scale: v })}
                />
                <SliderControl
                  label="Y Position"
                  value={getLayoutValue('header', 'y', 0.115)}
                  min={0.04}
                  max={0.35}
                  step={0.005}
                  onChange={(v) => updateLayoutPatch('header', { y: v })}
                />
              </div>
              <WaveControls
                waveAmplitude={config.header.wave_amplitude ?? 0}
                waveFrequency={config.header.wave_frequency ?? 1.5}
                wavePhase={config.header.wave_phase ?? 0}
                arc={config.header.arc ?? 0}
                tiltDeg={config.header.tilt_deg ?? 0}
                onChange={(patch) => updateSection('header', patch)}
              />
              <ShadowRow
                enabled={config.header.shadow_enabled ?? true}
                opacity={config.header.shadow_opacity ?? 0.16}
                onChange={(patch) => updateSection('header', patch)}
              />
            </div>
          )}
        </section>

        {/* Hero Typography */}
        <section className="space-y-2.5 pt-3 border-t border-slate-800">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-1.5 text-slate-400 font-semibold uppercase tracking-wide text-[11px]">
              <Type size={13} className="text-amber-400" />
              <span>Hero Typography</span>
            </div>
            <label className="flex items-center space-x-1 text-[11px] text-slate-400 cursor-pointer">
              <input
                type="checkbox"
                checked={config.hero.enabled}
                onChange={(e) => updateSection('hero', { enabled: e.target.checked })}
              />
              <span>Show</span>
            </label>
          </div>

          {config.hero.enabled && (
            <div className="space-y-2">
              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() => updateSection('hero', { style: 'hero' })}
                  className={`py-1.5 rounded-lg border text-[11px] font-semibold transition-all ${
                    config.hero.style === 'hero'
                      ? 'bg-amber-500/15 border-amber-400 text-amber-300'
                      : 'bg-slate-900 border-slate-800 text-slate-400 hover:border-slate-700'
                  }`}
                >
                  Stacked Hero (Option 2)
                </button>
                <button
                  onClick={() => updateSection('hero', { style: 'stacked_wave' })}
                  className={`py-1.5 rounded-lg border text-[11px] font-semibold transition-all ${
                    config.hero.style === 'stacked_wave'
                      ? 'bg-amber-500/15 border-amber-400 text-amber-300'
                      : 'bg-slate-900 border-slate-800 text-slate-400 hover:border-slate-700'
                  }`}
                >
                  Wave Repeat
                </button>
              </div>

              <textarea
                rows={3}
                value={config.hero.lines.join('\n')}
                onChange={(e) => updateSection('hero', { lines: e.target.value.split('\n') })}
                className="w-full bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1.5 text-slate-200 font-semibold focus:outline-none focus:border-amber-400"
              />

              <div className="grid grid-cols-2 gap-2">
                <select
                  value={config.hero.font}
                  onChange={(e) => updateSection('hero', { font: e.target.value })}
                  className="bg-slate-900 border border-slate-800 rounded-lg px-2 py-1 text-[11px] text-slate-200 focus:outline-none focus:border-amber-400"
                >
                  {FONT_OPTIONS.map((f) => (
                    <option key={f} value={f}>
                      {f}
                    </option>
                  ))}
                </select>
                <ColorSwatch
                  label="Text Color"
                  value={config.hero.color}
                  onChange={(hex) => updateSection('hero', { color: hex })}
                />
              </div>

              <div className="grid grid-cols-2 gap-x-3 gap-y-1.5">
                <SliderControl
                  label="Hero Scale"
                  value={getLayoutValue('hero', 'scale', 0.96)}
                  min={0.5}
                  max={1.35}
                  step={0.01}
                  display={`${getLayoutValue('hero', 'scale', 0.96).toFixed(2)}×`}
                  onChange={(v) => updateLayoutPatch('hero', { scale: v })}
                />
                <SliderControl
                  label="Y Position"
                  value={getLayoutValue('hero', 'y', 0.49)}
                  min={0.2}
                  max={0.8}
                  step={0.005}
                  onChange={(v) => updateLayoutPatch('hero', { y: v })}
                />
                <SliderControl
                  label="Line Gap"
                  value={getLayoutValue('hero', 'line_gap', 0.16)}
                  min={-0.1}
                  max={0.5}
                  step={0.01}
                  onChange={(v) => updateLayoutPatch('hero', { line_gap: v })}
                />
                <SliderControl
                  label="Vertical Stretch"
                  value={config.hero.aspect_y ?? 1.1}
                  min={0.75}
                  max={1.35}
                  step={0.01}
                  display={`${(config.hero.aspect_y ?? 1.1).toFixed(2)}×`}
                  onChange={(v) => updateSection('hero', { aspect_y: v })}
                />
              </div>

              {config.hero.style === 'stacked_wave' ? (
                <SliderControl
                  label="Repeat Count"
                  value={config.hero.repeat_count ?? 5}
                  min={2}
                  max={9}
                  step={1}
                  display={`${config.hero.repeat_count ?? 5} rows`}
                  onChange={(v) => updateSection('hero', { repeat_count: Math.round(v) })}
                />
              ) : (
                heroLines.length > 0 && (
                  <div className="bg-slate-900/40 border border-slate-800/80 rounded-lg p-2 space-y-1.5">
                    <span className="text-[10px] text-slate-400 font-semibold block">
                      Per-Line Scale &amp; X Offset
                    </span>
                    {heroLines.map((ln, idx) => (
                      <div key={`${idx}-${ln}`} className="grid grid-cols-[72px_1fr_1fr] items-center gap-2">
                        <span className="text-[10px] text-slate-300 truncate font-medium">{ln}</span>
                        <SliderControl
                          label="Size"
                          value={config.hero.line_scales?.[idx] ?? 1.0}
                          min={0.4}
                          max={1.4}
                          step={0.02}
                          onChange={(v) => updateHeroLineArray('line_scales', idx, v)}
                        />
                        <SliderControl
                          label="Offset X"
                          value={config.hero.line_offsets_x?.[idx] ?? 0.0}
                          min={-0.3}
                          max={0.3}
                          step={0.01}
                          onChange={(v) => updateHeroLineArray('line_offsets_x', idx, v)}
                        />
                      </div>
                    ))}
                  </div>
                )
              )}

              <WaveControls
                waveAmplitude={config.hero.wave_amplitude ?? 0.013}
                waveFrequency={config.hero.wave_frequency ?? 1.25}
                wavePhase={config.hero.wave_phase ?? 0.2}
                arc={config.hero.arc ?? 0}
                tiltDeg={config.hero.tilt_deg ?? 4.0}
                shearX={config.hero.shear_x ?? 0.04}
                onChange={(patch) => updateSection('hero', patch)}
              />
              <ShadowRow
                enabled={config.hero.shadow_enabled ?? true}
                opacity={config.hero.shadow_opacity ?? 0.18}
                onChange={(patch) => updateSection('hero', patch)}
              />
            </div>
          )}
        </section>

        {/* Megaphones */}
        <section className="space-y-2.5 pt-3 border-t border-slate-800">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-1.5 text-slate-400 font-semibold uppercase tracking-wide text-[11px]">
              <Megaphone size={13} className="text-amber-400" />
              <span>Megaphones</span>
            </div>
            <label className="flex items-center space-x-1 text-[11px] text-slate-400 cursor-pointer">
              <input
                type="checkbox"
                checked={config.megaphones.enabled}
                onChange={(e) => updateSection('megaphones', { enabled: e.target.checked })}
              />
              <span>Show</span>
            </label>
          </div>
          {config.megaphones.enabled && (
            <div className="space-y-2">
              <div className="grid grid-cols-3 gap-1.5">
                <ColorSwatch
                  label="Body"
                  value={config.megaphones.color}
                  onChange={(hex) => updateSection('megaphones', { color: hex })}
                />
                <ColorSwatch
                  label="Outline"
                  value={config.megaphones.outline_color}
                  onChange={(hex) => updateSection('megaphones', { outline_color: hex })}
                />
                <ColorSwatch
                  label="Accent"
                  value={config.megaphones.accent_color}
                  onChange={(hex) => updateSection('megaphones', { accent_color: hex })}
                />
              </div>
              {(['left', 'right'] as const).map((side) => {
                const pl = side === 'left' ? leftMega : rightMega;
                return (
                  <div key={side} className="bg-slate-900/50 border border-slate-800 rounded-lg p-2 space-y-1.5">
                    <label className="flex items-center space-x-2 text-[11px] font-semibold text-slate-300 cursor-pointer">
                      <input
                        type="checkbox"
                        checked={pl.enabled}
                        onChange={(e) => updateMegaphonePlacement(side, { enabled: e.target.checked })}
                      />
                      <span className="capitalize">{side} Megaphone</span>
                    </label>
                    {pl.enabled && (
                      <>
                        <XYInputs
                          x={pl.x}
                          y={pl.y}
                          onChange={(patch) => updateMegaphonePlacement(side, patch)}
                        />
                        <div className="grid grid-cols-2 gap-3">
                          <SliderControl
                            label="Scale"
                            value={pl.scale}
                            min={0.06}
                            max={0.35}
                            step={0.005}
                            onChange={(v) => updateMegaphonePlacement(side, { scale: v })}
                          />
                          <SliderControl
                            label="Angle (°)"
                            value={pl.angle}
                            min={-60}
                            max={60}
                            step={1}
                            display={`${pl.angle.toFixed(0)}°`}
                            onChange={(v) => updateMegaphonePlacement(side, { angle: v })}
                          />
                        </div>
                      </>
                    )}
                  </div>
                );
              })}
              <ShadowRow
                enabled={config.megaphones.shadow_enabled ?? true}
                opacity={config.megaphones.shadow_opacity ?? 0.14}
                onChange={(patch) => updateSection('megaphones', patch)}
              />
            </div>
          )}
        </section>

        {/* Yeahhh Meter Badge */}
        <section className="space-y-2.5 pt-3 border-t border-slate-800">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-1.5 text-slate-400 font-semibold uppercase tracking-wide text-[11px]">
              <Gauge size={13} className="text-amber-400" />
              <span>Yeahhh Meter</span>
            </div>
            <label className="flex items-center space-x-1 text-[11px] text-slate-400 cursor-pointer">
              <input
                type="checkbox"
                checked={config.yeahhh_meter.enabled}
                onChange={(e) => updateSection('yeahhh_meter', { enabled: e.target.checked })}
              />
              <span>Show</span>
            </label>
          </div>
          {config.yeahhh_meter.enabled && (
            <div className="space-y-2">
              <SliderControl
                label={`Needle Score (${config.yeahhh_meter.left_label} → ${config.yeahhh_meter.right_label})`}
                value={config.yeahhh_meter.score}
                min={0}
                max={100}
                step={1}
                display={`${Math.round(config.yeahhh_meter.score)}`}
                onChange={(v) => updateSection('yeahhh_meter', { score: v, needle_angle: null })}
              />
              <div className="grid grid-cols-2 gap-2">
                <input
                  type="text"
                  value={config.yeahhh_meter.left_label}
                  onChange={(e) => updateSection('yeahhh_meter', { left_label: e.target.value })}
                  placeholder="YES"
                  className="bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-amber-400"
                />
                <input
                  type="text"
                  value={config.yeahhh_meter.right_label}
                  onChange={(e) => updateSection('yeahhh_meter', { right_label: e.target.value })}
                  placeholder="NO"
                  className="bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-amber-400"
                />
              </div>
              <textarea
                rows={2}
                value={config.yeahhh_meter.caption_lines.join('\n')}
                onChange={(e) =>
                  updateSection('yeahhh_meter', { caption_lines: e.target.value.split('\n') })
                }
                className="w-full bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-amber-400"
              />
              <div className="grid grid-cols-2 gap-1.5">
                <ColorSwatch
                  label="Sticker"
                  value={config.yeahhh_meter.sticker_color}
                  onChange={(hex) => updateSection('yeahhh_meter', { sticker_color: hex })}
                />
                <ColorSwatch
                  label="Border"
                  value={config.yeahhh_meter.border_color}
                  onChange={(hex) => updateSection('yeahhh_meter', { border_color: hex })}
                />
                <ColorSwatch
                  label="Text"
                  value={config.yeahhh_meter.text_color}
                  onChange={(hex) => updateSection('yeahhh_meter', { text_color: hex })}
                />
                <ColorSwatch
                  label="Needle"
                  value={config.yeahhh_meter.needle_color}
                  onChange={(hex) => updateSection('yeahhh_meter', { needle_color: hex })}
                />
              </div>
              <div className="flex items-center gap-1.5">
                <span className="text-[10px] text-slate-400 shrink-0">Gauge Segments</span>
                {meterSegments.map((hex, i) => (
                  <input
                    key={i}
                    type="color"
                    value={hex}
                    onChange={(e) => updateMeterSegment(i, e.target.value)}
                    className="w-6 h-6 rounded border border-slate-700 cursor-pointer bg-transparent"
                    title={`Segment ${i + 1}`}
                  />
                ))}
              </div>
              <XYInputs
                x={getLayoutValue('yeahhh_meter', 'x', 0.258)}
                y={getLayoutValue('yeahhh_meter', 'y', 0.476)}
                onChange={(patch) => updateLayoutPatch('yeahhh_meter', patch)}
              />
              <div className="grid grid-cols-2 gap-3">
                <SliderControl
                  label="Scale"
                  value={getLayoutValue('yeahhh_meter', 'scale', 0.166)}
                  min={0.08}
                  max={0.35}
                  step={0.005}
                  onChange={(v) => updateLayoutPatch('yeahhh_meter', { scale: v })}
                />
                <SliderControl
                  label="Tilt (°)"
                  value={getLayoutValue('yeahhh_meter', 'angle', 11.0)}
                  min={-30}
                  max={30}
                  step={1}
                  display={`${getLayoutValue('yeahhh_meter', 'angle', 11.0).toFixed(0)}°`}
                  onChange={(v) => updateLayoutPatch('yeahhh_meter', { angle: v })}
                />
              </div>
              <ShadowRow
                enabled={config.yeahhh_meter.shadow_enabled ?? true}
                opacity={config.yeahhh_meter.shadow_opacity ?? 0.22}
                onChange={(patch) => updateSection('yeahhh_meter', patch)}
              />
            </div>
          )}
        </section>

        {/* Sticker Badge */}
        <section className="space-y-2.5 pt-3 border-t border-slate-800">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-1.5 text-slate-400 font-semibold uppercase tracking-wide text-[11px]">
              <Tag size={13} className="text-amber-400" />
              <span>Sticker Badge</span>
            </div>
            <label className="flex items-center space-x-1 text-[11px] text-slate-400 cursor-pointer">
              <input
                type="checkbox"
                checked={config.sticker.enabled}
                onChange={(e) => updateSection('sticker', { enabled: e.target.checked })}
              />
              <span>Show</span>
            </label>
          </div>
          {config.sticker.enabled && (
            <div className="space-y-2">
              <textarea
                rows={3}
                value={config.sticker.lines.join('\n')}
                onChange={(e) => updateSection('sticker', { lines: e.target.value.split('\n') })}
                className="w-full bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1.5 text-slate-200 font-semibold focus:outline-none focus:border-amber-400"
              />
              <div className="grid grid-cols-2 gap-1.5">
                <ColorSwatch
                  label="Fill"
                  value={config.sticker.fill_color}
                  onChange={(hex) => updateSection('sticker', { fill_color: hex })}
                />
                <ColorSwatch
                  label="Inner Border"
                  value={config.sticker.border_color}
                  onChange={(hex) => updateSection('sticker', { border_color: hex })}
                />
                <ColorSwatch
                  label="Outer Rim"
                  value={config.sticker.outer_border_color}
                  onChange={(hex) => updateSection('sticker', { outer_border_color: hex })}
                />
                <ColorSwatch
                  label="Text"
                  value={config.sticker.text_color}
                  onChange={(hex) => updateSection('sticker', { text_color: hex })}
                />
              </div>
              <XYInputs
                x={getLayoutValue('sticker', 'x', 0.715)}
                y={getLayoutValue('sticker', 'y', 0.772)}
                onChange={(patch) => updateLayoutPatch('sticker', patch)}
              />
              <div className="grid grid-cols-2 gap-3">
                <SliderControl
                  label="Scale"
                  value={getLayoutValue('sticker', 'scale', 0.305)}
                  min={0.14}
                  max={0.5}
                  step={0.01}
                  onChange={(v) => updateLayoutPatch('sticker', { scale: v })}
                />
                <SliderControl
                  label="Tilt (°)"
                  value={getLayoutValue('sticker', 'angle', 10.5)}
                  min={-30}
                  max={30}
                  step={1}
                  display={`${getLayoutValue('sticker', 'angle', 10.5).toFixed(0)}°`}
                  onChange={(v) => updateLayoutPatch('sticker', { angle: v })}
                />
              </div>
              <ShadowRow
                enabled={config.sticker.shadow_enabled ?? true}
                opacity={config.sticker.shadow_opacity ?? 0.24}
                onChange={(patch) => updateSection('sticker', patch)}
              />
            </div>
          )}
        </section>

        {/* Emojis Overlay */}
        <section className="space-y-2.5 pt-3 border-t border-slate-800">
          <div className="flex items-center space-x-1.5 text-slate-400 font-semibold uppercase tracking-wide text-[11px]">
            <Smile size={13} className="text-amber-400" />
            <span>Emojis</span>
          </div>
          <div className="flex flex-wrap gap-1.5">
            {QUICK_EMOJIS.map((em) => (
              <button
                key={em}
                onClick={() => addEmoji(em)}
                className="w-8 h-8 rounded-lg bg-slate-900 hover:bg-slate-800 border border-slate-800 text-base flex items-center justify-center transition-colors"
                title={`Add ${em}`}
              >
                {em}
              </button>
            ))}
          </div>
          <div className="flex gap-2">
            <input
              type="text"
              value={customEmoji}
              onChange={(e) => setCustomEmoji(e.target.value)}
              placeholder="Paste any emoji..."
              className="flex-1 bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-amber-400"
            />
            <button
              onClick={() => addEmoji(customEmoji)}
              className="flex items-center space-x-1 px-3 py-1.5 rounded-lg bg-amber-500/20 hover:bg-amber-500/30 border border-amber-500/50 text-amber-300 font-semibold transition-colors"
            >
              <Plus size={13} />
              <span>Add</span>
            </button>
          </div>
          {emojis.length > 0 && (
            <div className="space-y-2">
              {emojis.map((em) => {
                const eff = getEmojiEffective(em);
                return (
                  <div key={em.id} className="bg-slate-900/50 border border-slate-800 rounded-lg p-2 space-y-1.5">
                    <div className="flex items-center justify-between">
                      <label className="flex items-center space-x-2 cursor-pointer">
                        <input
                          type="checkbox"
                          checked={em.enabled}
                          onChange={(e) => updateEmoji(em.id, { enabled: e.target.checked })}
                        />
                        <span className="text-base leading-none">{em.emoji}</span>
                        {isWidescreen && em.widescreen && (
                          <span className="text-[9px] text-amber-300 bg-amber-500/10 border border-amber-500/30 rounded px-1">
                            16:9 override
                          </span>
                        )}
                      </label>
                      <button
                        onClick={() => removeEmoji(em.id)}
                        className="p-1 text-slate-500 hover:text-rose-400 transition-colors"
                        title="Remove emoji"
                      >
                        <Trash2 size={13} />
                      </button>
                    </div>
                    <XYInputs
                      x={eff.x}
                      y={eff.y}
                      onChange={(patch) => updateEmojiPlacement(em.id, patch)}
                    />
                    <div className="grid grid-cols-2 gap-3">
                      <SliderControl
                        label="Scale"
                        value={eff.scale}
                        min={0.04}
                        max={0.35}
                        step={0.005}
                        onChange={(v) => updateEmojiPlacement(em.id, { scale: v })}
                      />
                      <SliderControl
                        label="Angle (°)"
                        value={eff.angle}
                        min={-60}
                        max={60}
                        step={1}
                        display={`${eff.angle.toFixed(0)}°`}
                        onChange={(v) => updateEmojiPlacement(em.id, { angle: v })}
                      />
                    </div>
                  </div>
                );
              })}
              <ShadowRow
                enabled={config.emoji_shadow_enabled ?? true}
                opacity={config.emoji_shadow_opacity ?? 0.18}
                onChange={(patch) =>
                  setConfig((prev) => ({
                    ...prev,
                    ...(patch.shadow_enabled !== undefined ? { emoji_shadow_enabled: patch.shadow_enabled } : {}),
                    ...(patch.shadow_opacity !== undefined ? { emoji_shadow_opacity: patch.shadow_opacity } : {}),
                  }))
                }
              />
            </div>
          )}
        </section>

        {/* Footer CTA */}
        <section className="space-y-2 pt-3 border-t border-slate-800 pb-6">
          <div className="flex items-center justify-between">
            <span className="text-slate-400 font-semibold uppercase tracking-wide text-[11px]">
              Footer Line
            </span>
            <label className="flex items-center space-x-1 text-[11px] text-slate-400 cursor-pointer">
              <input
                type="checkbox"
                checked={config.footer.enabled}
                onChange={(e) => updateSection('footer', { enabled: e.target.checked })}
              />
              <span>Show</span>
            </label>
          </div>
          {config.footer.enabled && (
            <div className="space-y-2">
              <input
                type="text"
                value={config.footer.text}
                onChange={(e) => updateSection('footer', { text: e.target.value })}
                className="w-full bg-slate-900 border border-slate-800 rounded-lg px-2.5 py-1.5 text-slate-200 focus:outline-none focus:border-amber-400"
              />
              <div className="grid grid-cols-2 gap-2">
                <select
                  value={config.footer.font}
                  onChange={(e) => updateSection('footer', { font: e.target.value })}
                  className="bg-slate-900 border border-slate-800 rounded-lg px-2 py-1 text-[11px] text-slate-200 focus:outline-none focus:border-amber-400"
                >
                  {FONT_OPTIONS.map((f) => (
                    <option key={f} value={f}>
                      {f}
                    </option>
                  ))}
                </select>
                <ColorSwatch
                  label="Text Color"
                  value={config.footer.color}
                  onChange={(hex) => updateSection('footer', { color: hex })}
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <SliderControl
                  label="Footer Text Size"
                  value={getLayoutValue('footer', 'scale', 1.0)}
                  min={0.45}
                  max={2.2}
                  step={0.05}
                  display={`${getLayoutValue('footer', 'scale', 1.0).toFixed(2)}×`}
                  onChange={(v) => updateLayoutPatch('footer', { scale: v })}
                />
                <SliderControl
                  label="Y Position"
                  value={getLayoutValue('footer', 'y', 0.935)}
                  min={0.75}
                  max={0.97}
                  step={0.005}
                  onChange={(v) => updateLayoutPatch('footer', { y: v })}
                />
              </div>
              <div className="flex items-center justify-between gap-2">
                <label className="flex items-center space-x-1.5 text-[11px] text-slate-400 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={Boolean(config.footer.allow_wrap)}
                    onChange={(e) => updateSection('footer', { allow_wrap: e.target.checked })}
                  />
                  <span>Allow 2-line wrap</span>
                </label>
                {footerClamped && (
                  <span className="flex items-center space-x-1 text-[10px] text-amber-300 bg-amber-500/10 border border-amber-500/30 rounded px-1.5 py-0.5">
                    <AlertCircle size={11} />
                    <span>Clamped to safe margin</span>
                  </span>
                )}
              </div>
              <WaveControls
                waveAmplitude={config.footer.wave_amplitude ?? 0}
                waveFrequency={config.footer.wave_frequency ?? 1.5}
                wavePhase={config.footer.wave_phase ?? 0}
                arc={config.footer.arc ?? 0}
                tiltDeg={config.footer.tilt_deg ?? 0}
                onChange={(patch) => updateSection('footer', patch)}
              />
              <ShadowRow
                enabled={config.footer.shadow_enabled ?? true}
                opacity={config.footer.shadow_opacity ?? 0.26}
                onChange={(patch) => updateSection('footer', patch)}
              />
            </div>
          )}
        </section>
      </div>

      {/* Right Live Preview & Export Area */}
      <div className="flex-1 flex flex-col bg-[#080c14] overflow-hidden">
        {/* Toolbar */}
        <div className="min-h-12 border-b border-slate-800/80 px-5 py-2 flex flex-wrap items-center justify-between gap-2 bg-[#0b101b] shrink-0">
          <div className="flex items-center space-x-3 text-xs">
            <button
              onClick={() => setShowSafeMargins((v) => !v)}
              className={`flex items-center space-x-1.5 px-2.5 py-1 rounded-lg border transition-colors ${
                showSafeMargins
                  ? 'bg-cyan-500/15 border-cyan-500 text-cyan-300'
                  : 'bg-slate-900 border-slate-800 text-slate-400 hover:text-slate-200'
              }`}
            >
              <Eye size={13} />
              <span>Safe Margins</span>
            </button>
            {isRenderingPreview && (
              <span className="flex items-center space-x-1.5 text-slate-400">
                <RefreshCw size={12} className="animate-spin text-amber-400" />
                <span>Updating...</span>
              </span>
            )}
            {statusMessage && (
              <span className="flex items-center space-x-1.5 text-emerald-400">
                <CheckCircle2 size={13} />
                <span>{statusMessage}</span>
              </span>
            )}
            {errorMessage && <span className="text-rose-400">{errorMessage}</span>}
          </div>

          <div className="flex flex-wrap items-center gap-2 text-xs">
            <input
              type="text"
              value={exportPrefix}
              onChange={(e) => setExportPrefix(e.target.value)}
              placeholder="Filename prefix..."
              className="w-36 bg-slate-900 border border-slate-800 rounded-lg px-2 py-1 text-[11px] text-slate-200 focus:outline-none focus:border-amber-400"
            />
            <select
              value={exportFormat}
              onChange={(e) => setExportFormat(e.target.value as 'png' | 'jpg' | 'webp')}
              className="bg-slate-900 border border-slate-800 rounded-lg px-2 py-1 text-[11px] text-slate-200 focus:outline-none focus:border-amber-400"
            >
              <option value="png">PNG</option>
              <option value="jpg">JPG</option>
              <option value="webp">WEBP</option>
            </select>
            {exportFormat !== 'png' && (
              <label className="flex items-center space-x-1.5 text-[10px] text-slate-400">
                <span>Q{exportQuality}</span>
                <input
                  type="range"
                  min={50}
                  max={100}
                  step={1}
                  value={exportQuality}
                  onChange={(e) => setExportQuality(parseInt(e.target.value, 10))}
                  className="w-16 accent-amber-400 h-1.5"
                />
              </label>
            )}
            <button
              onClick={() => handleExport([activeSize])}
              disabled={isExporting}
              className="flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-xs font-semibold text-slate-200 disabled:opacity-50 transition-colors"
            >
              <Download size={13} />
              <span>Export {activeSize === 'widescreen_1920' ? '16:9' : activeSize === 'square_2048' ? '2048' : '1080'}</span>
            </button>
            <button
              onClick={() => handleExport(['square_1080', 'square_2048', 'widescreen_1920'])}
              disabled={isExporting}
              className="flex items-center space-x-1.5 px-3.5 py-1.5 rounded-lg bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-400 hover:to-orange-400 text-slate-950 font-bold text-xs shadow-md shadow-amber-500/20 disabled:opacity-50 transition-all"
            >
              <Download size={13} />
              <span>{isExporting ? 'Exporting...' : 'Export All 3'}</span>
            </button>
          </div>
        </div>

        {/* Preview Stage */}
        <div className="flex-1 flex flex-col items-center justify-center p-6 overflow-hidden">
          {previewUrl ? (
            <img
              src={previewUrl}
              alt="Agreeably thumbnail preview"
              className="max-w-full max-h-[calc(100%-3rem)] object-contain rounded-xl shadow-2xl border border-slate-800"
            />
          ) : (
            <div className="text-slate-500 text-xs">Rendering preview...</div>
          )}

          {exportedFiles.length > 0 && (
            <div className="mt-4 flex flex-wrap items-center justify-center gap-2">
              {exportedFiles.map((f) => (
                <a
                  key={f.url}
                  href={f.url}
                  download={f.filename}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/40 text-emerald-300 hover:bg-emerald-500/20 text-xs font-medium transition-colors"
                >
                  <Download size={12} />
                  <span>{f.filename}</span>
                  <span className="text-[10px] text-emerald-400/70">
                    ({Math.round(f.size_bytes / 1024)} KB)
                  </span>
                </a>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
