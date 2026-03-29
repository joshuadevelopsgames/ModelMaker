import React, { useState, useRef, useEffect, useCallback } from "react";
import * as THREE from "three";
import {
  Home,
  Sparkles,
  Wrench,
  Grid3X3,
  ChevronRight,
  ChevronDown,
  Search,
  Box,
  Move,
  RotateCw,
  Maximize,
  Paintbrush,
  Eraser,
  Undo,
  Redo,
  Download,
  Settings,
  MousePointer,
  Eye,
  EyeOff,
} from "lucide-react";

// Color palette constants
const colors = {
  bgBase: "#09090b",
  bgSurface: "#111113",
  bgElevated: "#18181b",
  bgInput: "#1c1c20",
  bgHover: "#27272a",
  border: "#27272a",
  borderSubtle: "#1e1e22",
  borderHover: "#3f3f46",
  textPrimary: "#fafafa",
  textSecondary: "#a1a1aa",
  textMuted: "#71717a",
  accent: "#5eead4",
  accentDim: "#0d9488",
  editorBg: "#0c1117",
  gridMajor: "#1a2233",
  gridMinor: "#131a24",
};

// Pixel art silhouette components
const EvokerSilhouette = ({ color }) => (
  <svg viewBox="0 0 8 12" className="w-full h-full" style={{ imageRendering: "pixelated" }}>
    <rect x="3" y="0" width="2" height="2" fill={color} opacity="0.8" />
    <rect x="2" y="2" width="4" height="2" fill={color} opacity="0.6" />
    <rect x="1" y="3" width="1" height="2" fill={color} opacity="0.5" />
    <rect x="6" y="3" width="1" height="2" fill={color} opacity="0.5" />
    <rect x="2" y="5" width="4" height="4" fill={color} opacity="0.4" />
    <rect x="2" y="9" width="2" height="3" fill={color} opacity="0.3" />
    <rect x="4" y="9" width="2" height="3" fill={color} opacity="0.3" />
  </svg>
);

const ZombieSilhouette = ({ color }) => (
  <svg viewBox="0 0 8 12" className="w-full h-full" style={{ imageRendering: "pixelated" }}>
    <rect x="3" y="0" width="2" height="2" fill={color} opacity="0.8" />
    <rect x="2" y="2" width="4" height="3" fill={color} opacity="0.7" />
    <rect x="1" y="4" width="2" height="3" fill={color} opacity="0.5" />
    <rect x="5" y="4" width="2" height="3" fill={color} opacity="0.5" />
    <rect x="2" y="7" width="4" height="2" fill={color} opacity="0.6" />
    <rect x="2" y="9" width="2" height="3" fill={color} opacity="0.4" />
    <rect x="4" y="9" width="2" height="3" fill={color} opacity="0.4" />
  </svg>
);

const SentinelSilhouette = ({ color }) => (
  <svg viewBox="0 0 8 14" className="w-full h-full" style={{ imageRendering: "pixelated" }}>
    <rect x="3" y="0" width="2" height="2" fill={color} opacity="0.8" />
    <rect x="2" y="2" width="4" height="3" fill={color} opacity="0.7" />
    <rect x="1" y="5" width="2" height="4" fill={color} opacity="0.6" />
    <rect x="5" y="5" width="2" height="4" fill={color} opacity="0.6" />
    <rect x="2" y="9" width="4" height="2" fill={color} opacity="0.7" />
    <rect x="2" y="11" width="2" height="3" fill={color} opacity="0.5" />
    <rect x="4" y="11" width="2" height="3" fill={color} opacity="0.5" />
  </svg>
);

const PhantomSilhouette = ({ color }) => (
  <svg viewBox="0 0 10 8" className="w-full h-full" style={{ imageRendering: "pixelated" }}>
    <rect x="4" y="0" width="2" height="2" fill={color} opacity="0.8" />
    <rect x="1" y="2" width="8" height="3" fill={color} opacity="0.6" />
    <rect x="0" y="3" width="2" height="2" fill={color} opacity="0.4" />
    <rect x="8" y="3" width="2" height="2" fill={color} opacity="0.4" />
    <rect x="2" y="5" width="6" height="3" fill={color} opacity="0.5" />
  </svg>
);

// Main App Component
export default function ModelMakerApp() {
  const [currentView, setCurrentView] = useState("home");
  const [selectedBone, setSelectedBone] = useState("head");
  const [generationProgress, setGenerationProgress] = useState(0);
  const [isGenerating, setIsGenerating] = useState(false);
  const [mobPrompt, setMobPrompt] = useState("");
  const [baseType, setBaseType] = useState("Humanoid");
  const [styleType, setStyleType] = useState("Vanilla");
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedFilter, setSelectedFilter] = useState("All");
  const [expandedBones, setExpandedBones] = useState({ body: true });
  const [visibleBones, setVisibleBones] = useState({
    head: true,
    chest: true,
    abdomen: true,
    pelvis: true,
    left_arm: true,
    right_arm: true,
    left_leg: true,
    right_leg: true,
  });

  const handleGenerate = useCallback(() => {
    if (!mobPrompt.trim()) return;
    setIsGenerating(true);
    setGenerationProgress(0);

    const steps = [
      "Researching reference...",
      "Building geometry...",
      "Painting texture...",
      "Rigging bones...",
    ];
    let stepIndex = 0;

    const interval = setInterval(() => {
      stepIndex++;
      const progress = Math.min((stepIndex / (steps.length + 2)) * 100, 99);
      setGenerationProgress(progress);

      if (stepIndex > steps.length) {
        clearInterval(interval);
        setGenerationProgress(100);
        setTimeout(() => {
          setIsGenerating(false);
          setCurrentView("editor");
        }, 500);
      }
    }, 800);
  }, [mobPrompt]);

  return (
    <div style={{ backgroundColor: colors.bgBase }} className="min-h-screen text-white font-sans">
      {/* Navigation Bar */}
      <nav
        style={{ backgroundColor: colors.bgSurface, borderColor: colors.border }}
        className="fixed top-0 left-0 right-0 h-16 border-b backdrop-blur-sm z-50 flex items-center justify-between px-8"
      >
        <div className="flex items-center gap-3">
          <div
            style={{ backgroundColor: colors.bgInput }}
            className="w-8 h-8 rounded-md flex items-center justify-center"
          >
            <Box className="w-5 h-5" style={{ color: colors.accent }} />
          </div>
          <span className="text-sm font-semibold" style={{ color: colors.textPrimary }}>
            Model Maker
          </span>
        </div>

        <div
          style={{ backgroundColor: colors.bgElevated, borderColor: colors.border }}
          className="flex gap-1 border rounded-lg p-1"
        >
          {[
            { id: "home", icon: Home, label: "Home" },
            { id: "ai", icon: Sparkles, label: "AI Create" },
            { id: "editor", icon: Wrench, label: "Editor" },
            { id: "gallery", icon: Grid3X3, label: "Gallery" },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setCurrentView(tab.id)}
              style={{
                backgroundColor:
                  currentView === tab.id ? colors.bgHover : "transparent",
                color:
                  currentView === tab.id ? colors.textPrimary : colors.textSecondary,
              }}
              className="px-3 py-1.5 text-sm rounded-md transition-colors flex items-center gap-2"
            >
              <tab.icon className="w-4 h-4" />
              {tab.label}
            </button>
          ))}
        </div>

        <button
          style={{ color: colors.textSecondary }}
          className="w-8 h-8 rounded-md flex items-center justify-center hover:bg-zinc-800/50 transition-colors"
        >
          <Settings className="w-5 h-5" />
        </button>
      </nav>

      {/* Main Content */}
      <div className="pt-16 min-h-screen">
        {currentView === "home" && <HomeView setCurrentView={setCurrentView} />}
        {currentView === "ai" && (
          <AICreateView
            mobPrompt={mobPrompt}
            setMobPrompt={setMobPrompt}
            baseType={baseType}
            setBaseType={setBaseType}
            styleType={styleType}
            setStyleType={setStyleType}
            onGenerate={handleGenerate}
            isGenerating={isGenerating}
            progress={generationProgress}
          />
        )}
        {currentView === "editor" && (
          <EditorView
            selectedBone={selectedBone}
            setSelectedBone={setSelectedBone}
            expandedBones={expandedBones}
            setExpandedBones={setExpandedBones}
            visibleBones={visibleBones}
            setVisibleBones={setVisibleBones}
          />
        )}
        {currentView === "gallery" && (
          <GalleryView
            searchQuery={searchQuery}
            setSearchQuery={setSearchQuery}
            selectedFilter={selectedFilter}
            setSelectedFilter={setSelectedFilter}
          />
        )}
      </div>
    </div>
  );
}

// Home View Component - Product Showcase
function HomeView({ setCurrentView }) {
  const dotGridStyle = {
    backgroundImage:
      "radial-gradient(circle, #1a1a1e 1px, transparent 1px)",
    backgroundSize: "32px 32px",
  };

  const heroGlowStyle = {
    background: "radial-gradient(ellipse at 50% 0%, rgba(99,102,241,0.08) 0%, transparent 60%)",
  };

  return (
    <div style={{ backgroundColor: colors.bgBase }}>
      {/* Hero Section */}
      <div
        style={{
          ...dotGridStyle,
          ...heroGlowStyle,
          backgroundColor: colors.bgBase,
        }}
        className="relative h-80 flex flex-col items-center justify-center px-8 overflow-hidden"
      >
        <h1
          style={{ color: colors.textPrimary }}
          className="text-5xl font-light tracking-tight text-center mb-4"
        >
          Model Maker
        </h1>
        <p
          style={{ color: colors.textSecondary }}
          className="text-lg text-center mb-8 max-w-2xl"
        >
          Design Minecraft entities with AI or by hand
        </p>
        <div className="flex gap-4 items-center">
          <button
            onClick={() => setCurrentView("ai")}
            style={{ backgroundColor: colors.textPrimary, color: colors.bgBase }}
            className="px-6 py-2.5 rounded-lg text-sm font-medium hover:bg-white transition-colors flex items-center gap-2"
          >
            <Sparkles className="w-4 h-4" />
            Start Creating
          </button>
          <button
            onClick={() => setCurrentView("editor")}
            style={{ borderColor: colors.borderHover, color: colors.textSecondary }}
            className="px-6 py-2.5 border rounded-lg text-sm font-medium hover:text-white transition-colors"
          >
            Open Editor
          </button>
        </div>
      </div>

      {/* Feature Cards - Asymmetric */}
      <div className="px-12 py-12">
        <div className="grid grid-cols-3 gap-6 mb-12">
          {/* AI Generation Card - Larger */}
          <div
            style={{
              backgroundColor: colors.bgElevated,
              borderColor: colors.border,
            }}
            className="col-span-2 border rounded-lg p-6 hover:border-emerald-900/50 transition-colors group"
          >
            <div className="flex items-start gap-4 mb-4">
              <div
                style={{ backgroundColor: colors.bgInput }}
                className="w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0"
              >
                <Sparkles className="w-5 h-5" style={{ color: colors.accent }} />
              </div>
              <div className="flex-1">
                <h3 style={{ color: colors.textPrimary }} className="text-lg font-medium mb-1">
                  AI Generation
                </h3>
                <p style={{ color: colors.textSecondary }} className="text-sm mb-4">
                  Describe any Minecraft mob and watch AI build it from scratch — geometry, textures, and rigging all in seconds.
                </p>
              </div>
            </div>
            <div
              style={{
                backgroundColor: colors.bgInput,
                borderColor: colors.borderSubtle,
              }}
              className="border rounded-md p-3 bg-opacity-50"
            >
              <p
                style={{ color: colors.textMuted }}
                className="text-xs italic"
              >
                "Describe an evil evoker illager with dark robes and glowing runes..."
              </p>
            </div>
          </div>

          {/* Visual Editor Card */}
          <div
            style={{
              backgroundColor: colors.bgElevated,
              borderColor: colors.border,
            }}
            className="border rounded-lg p-6 hover:border-indigo-900/50 transition-colors"
          >
            <div className="mb-4">
              <div
                style={{ backgroundColor: colors.editorBg }}
                className="w-full h-32 rounded-md border border-zinc-800/50 flex items-center justify-center gap-1 p-2"
              >
                {/* Blockbench-inspired layout diagram */}
                <div style={{ backgroundColor: colors.bgInput }} className="w-1/4 h-full rounded" />
                <div style={{ backgroundColor: colors.bgInput }} className="flex-1 h-full rounded" />
                <div style={{ backgroundColor: colors.bgInput }} className="w-1/4 h-full rounded" />
              </div>
            </div>
            <h3 style={{ color: colors.textPrimary }} className="text-lg font-medium mb-1">
              Visual Editor
            </h3>
            <p style={{ color: colors.textSecondary }} className="text-sm">
              Blockbench-inspired workspace with real-time 3D viewport and bone rigging.
            </p>
          </div>
        </div>

        {/* Recent Models Section */}
        <div className="mb-12">
          <div className="flex items-center justify-between mb-4">
            <p
              style={{ color: colors.textMuted }}
              className="text-xs uppercase tracking-widest font-medium"
            >
              Recent Models
            </p>
            <button
              style={{ color: colors.textMuted }}
              className="text-xs hover:text-white transition-colors"
            >
              View all
            </button>
          </div>
          <div className="grid grid-cols-4 gap-3">
            {[
              { name: "Evil Evoker", type: "Humanoid", bg: "#5b1d5a", color: "#c084fc", Silhouette: EvokerSilhouette },
              { name: "Armored Zombie", type: "Humanoid", bg: "#1a3a2e", color: "#22c55e", Silhouette: ZombieSilhouette },
              { name: "Iron Sentinel", type: "Humanoid", bg: "#2a2a32", color: "#a1a1aa", Silhouette: SentinelSilhouette },
              { name: "Nether Phantom", type: "Flying", bg: "#5a1a1a", color: "#ef4444", Silhouette: PhantomSilhouette },
            ].map((model, idx) => (
              <div
                key={idx}
                style={{
                  backgroundColor: colors.bgInput,
                  borderColor: colors.borderSubtle,
                }}
                className="border rounded-lg p-3 flex items-center gap-3 hover:border-zinc-700 transition-colors h-20"
              >
                <div
                  style={{ backgroundColor: model.bg }}
                  className="w-12 h-12 rounded-md flex-shrink-0 flex items-center justify-center"
                >
                  <div className="w-8 h-8" style={{ color: model.color }}>
                    <model.Silhouette color={model.color} />
                  </div>
                </div>
                <div className="flex-1 min-w-0">
                  <p style={{ color: colors.textPrimary }} className="text-sm font-medium truncate">
                    {model.name}
                  </p>
                  <p style={{ color: colors.textMuted }} className="text-xs truncate">
                    {model.type}
                  </p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Stats Row */}
        <div className="flex gap-8 items-center justify-start">
          {[
            { num: "12", label: "Models" },
            { num: "48", label: "Bones" },
            { num: "6", label: "Textures" },
          ].map((stat, idx) => (
            <div key={idx} className="flex items-baseline gap-2">
              <p
                style={{ color: colors.textPrimary }}
                className="text-2xl font-light"
              >
                {stat.num}
              </p>
              <p
                style={{ color: colors.textMuted }}
                className="text-xs uppercase tracking-widest"
              >
                {stat.label}
              </p>
              {idx < 2 && <div style={{ backgroundColor: colors.borderSubtle }} className="w-px h-6 ml-2" />}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// AI Create View Component
function AICreateView({
  mobPrompt,
  setMobPrompt,
  baseType,
  setBaseType,
  styleType,
  setStyleType,
  onGenerate,
  isGenerating,
  progress,
}) {
  const steps = [
    { label: "Researching reference", complete: progress > 25 },
    { label: "Building geometry", complete: progress > 50 },
    { label: "Painting texture", complete: progress > 75 },
    { label: "Rigging bones", complete: progress > 90 },
  ];

  const aiGlowStyle = {
    background: "radial-gradient(ellipse at 50% 30%, rgba(16,185,129,0.06) 0%, transparent 50%)",
  };

  const dotGridStyle = {
    backgroundImage:
      "radial-gradient(circle, #161d26 1px, transparent 1px)",
    backgroundSize: "32px 32px",
  };

  return (
    <div className="flex h-[calc(100vh-4rem)]">
      {/* Left Panel - Command Palette Style */}
      <div
        style={{
          backgroundColor: colors.bgSurface,
          borderColor: colors.border,
        }}
        className="w-96 border-r p-8 overflow-y-auto flex flex-col"
      >
        <p
          style={{ color: colors.textMuted }}
          className="text-[10px] uppercase tracking-widest font-medium mb-6"
        >
          AI Generation
        </p>

        {/* Prompt Input with Icon */}
        <div className="mb-6 relative flex-1">
          <Sparkles
            className="absolute top-4 left-4 w-4 h-4"
            style={{ color: colors.textMuted }}
          />
          <textarea
            value={mobPrompt}
            onChange={(e) => setMobPrompt(e.target.value)}
            placeholder="Describe an evil evoker illager with dark robes..."
            style={{
              backgroundColor: colors.bgInput,
              borderColor: colors.borderSubtle,
              color: colors.textPrimary,
            }}
            className="w-full h-32 border rounded-lg pl-10 pr-4 py-3 text-sm resize-none focus:outline-none focus:border-zinc-500 transition-colors placeholder:text-zinc-600"
          />
        </div>

        <div style={{ borderColor: colors.borderSubtle }} className="border-t my-5" />

        {/* Parameters Section */}
        <div className="mb-6">
          <p
            style={{ color: colors.textMuted }}
            className="text-[10px] uppercase tracking-widest font-medium mb-4"
          >
            Parameters
          </p>
          <div className="grid grid-cols-2 gap-3 mb-4">
            <div>
              <label style={{ color: colors.textMuted }} className="block text-xs mb-2">
                Base Type
              </label>
              <select
                value={baseType}
                onChange={(e) => setBaseType(e.target.value)}
                style={{
                  backgroundColor: colors.bgInput,
                  borderColor: colors.borderSubtle,
                  color: colors.textPrimary,
                }}
                className="w-full border rounded-md px-2 py-1.5 text-xs focus:outline-none focus:border-zinc-500 transition-colors"
              >
                {["Humanoid", "Quadruped", "Flying", "Custom"].map((type) => (
                  <option key={type} value={type}>
                    {type}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label style={{ color: colors.textMuted }} className="block text-xs mb-2">
                Art Style
              </label>
              <select
                value={styleType}
                onChange={(e) => setStyleType(e.target.value)}
                style={{
                  backgroundColor: colors.bgInput,
                  borderColor: colors.borderSubtle,
                  color: colors.textPrimary,
                }}
                className="w-full border rounded-md px-2 py-1.5 text-xs focus:outline-none focus:border-zinc-500 transition-colors"
              >
                {["Vanilla", "Stylized", "Realistic", "Cartoon"].map((style) => (
                  <option key={style} value={style}>
                    {style}
                  </option>
                ))}
              </select>
            </div>
          </div>

          {/* Toggle Switches */}
          <div className="space-y-2">
            {["Rigged bones", "Animated", "Textured"].map((option) => (
              <div key={option} className="flex items-center gap-2">
                <div
                  style={{ backgroundColor: colors.bgInput }}
                  className="w-8 h-4 rounded-sm cursor-pointer flex items-center p-0.5 hover:bg-zinc-700 transition-colors"
                >
                  <div style={{ backgroundColor: colors.accent }} className="w-3 h-3 rounded-sm ml-auto" />
                </div>
                <label style={{ color: colors.textSecondary }} className="text-sm cursor-pointer">
                  {option}
                </label>
              </div>
            ))}
          </div>
        </div>

        <div style={{ borderColor: colors.borderSubtle }} className="border-t my-5" />

        {/* Generate Button */}
        <button
          onClick={onGenerate}
          disabled={isGenerating || !mobPrompt.trim()}
          style={{
            backgroundColor: !isGenerating && mobPrompt.trim() ? colors.textPrimary : colors.bgInput,
            color: !isGenerating && mobPrompt.trim() ? colors.bgBase : colors.textMuted,
          }}
          className="w-full rounded-lg px-4 py-2.5 text-sm font-medium transition-colors disabled:cursor-not-allowed flex items-center justify-center gap-2"
        >
          <Sparkles className="w-4 h-4" />
          {isGenerating ? "Generating..." : "Generate"}
        </button>

        {/* Progress Section */}
        {isGenerating && (
          <div className="mt-6">
            <div
              style={{ backgroundColor: colors.bgInput }}
              className="w-full h-0.5 rounded-full overflow-hidden mb-4"
            >
              <div
                style={{
                  width: `${progress}%`,
                  backgroundColor: colors.accent,
                }}
                className="h-full transition-all duration-300"
              />
            </div>
            <div className="space-y-2">
              {steps.map((step, idx) => (
                <div key={idx} className="flex items-center gap-2">
                  <div
                    style={{
                      backgroundColor: step.complete ? colors.accent : colors.bgInput,
                    }}
                    className="w-2 h-2 rounded-full"
                  />
                  <p
                    style={{
                      color: step.complete ? colors.accent : colors.textMuted,
                    }}
                    className="text-xs"
                  >
                    {step.label}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Right Panel - Preview */}
      <div
        style={{
          backgroundColor: colors.editorBg,
          ...dotGridStyle,
          ...aiGlowStyle,
        }}
        className="flex-1 flex items-center justify-center relative overflow-hidden"
      >
        {isGenerating ? (
          <div className="flex flex-col items-center gap-4">
            <div
              className="w-16 h-16 border-2 animate-pulse"
              style={{ borderColor: colors.textMuted }}
            />
            <p style={{ color: colors.textMuted }} className="text-sm">
              Building your entity...
            </p>
          </div>
        ) : (
          <div className="text-center">
            <div className="flex items-center justify-center gap-2 mb-4">
              <div style={{ backgroundColor: colors.textMuted }} className="w-8 h-0.5" />
              <div style={{ backgroundColor: colors.textMuted }} className="w-0.5 h-8" />
              <div style={{ backgroundColor: colors.textMuted }} className="w-8 h-0.5" />
            </div>
            <p style={{ color: colors.textMuted }} className="text-xs">
              Your entity will render here
            </p>
          </div>
        )}
        <p
          style={{ color: colors.textMuted }}
          className="absolute bottom-4 left-1/2 -translate-x-1/2 text-[10px]"
        >
          Preview will update in real-time
        </p>
      </div>
    </div>
  );
}

// Editor View Component
function EditorView({ selectedBone, setSelectedBone, expandedBones, setExpandedBones, visibleBones, setVisibleBones }) {
  const boneStructure = {
    body: ["head", "chest", "abdomen", "pelvis"],
    limbs: ["left_arm", "right_arm", "left_leg", "right_leg"],
    details: ["left_hand", "right_hand", "left_foot", "right_foot"],
  };

  const toggleBone = (group) => {
    setExpandedBones((prev) => ({
      ...prev,
      [group]: !prev[group],
    }));
  };

  const toggleVisibility = (bone, e) => {
    e.stopPropagation();
    setVisibleBones((prev) => ({
      ...prev,
      [bone]: !prev[bone],
    }));
  };

  const textureCanvasRef = useRef(null);

  useEffect(() => {
    const canvas = textureCanvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    const size = 128;
    canvas.width = size;
    canvas.height = size;
    const px = size / 16;

    // Dark background
    ctx.fillStyle = "#111113";
    ctx.fillRect(0, 0, size, size);

    // Grid lines
    ctx.strokeStyle = "#1e1e22";
    ctx.lineWidth = 0.5;
    for (let i = 0; i <= 16; i++) {
      ctx.beginPath();
      ctx.moveTo(i * px, 0);
      ctx.lineTo(i * px, size);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(0, i * px);
      ctx.lineTo(size, i * px);
      ctx.stroke();
    }

    // Sample painted pixels
    const paintPixel = (x, y, color) => {
      ctx.fillStyle = color;
      ctx.fillRect(x * px + 0.5, y * px + 0.5, px - 1, px - 1);
    };
    for (let x = 2; x < 5; x++) for (let y = 2; y < 5; y++) paintPixel(x, y, "#8B7355");
    for (let x = 6; x < 10; x++) for (let y = 6; y < 10; y++) paintPixel(x, y, "#2d1f4e");
  }, []);

  return (
    <div className="flex h-[calc(100vh-4rem)]">
      {/* Left Sidebar - Bones / Outliner */}
      <div
        style={{
          backgroundColor: colors.bgSurface,
          borderColor: colors.border,
        }}
        className="w-56 border-r flex flex-col"
      >
        {/* Mode Tabs */}
        <div
          style={{ borderColor: colors.borderSubtle }}
          className="border-b px-4 pt-4 pb-3 flex gap-1"
        >
          {["Edit", "Paint", "Animate"].map((mode) => (
            <button
              key={mode}
              style={{
                backgroundColor: mode === "Edit" ? colors.bgInput : "transparent",
                color: mode === "Edit" ? colors.textPrimary : colors.textSecondary,
              }}
              className="text-xs px-2 py-1 rounded-sm hover:text-white transition-colors"
            >
              {mode}
            </button>
          ))}
        </div>

        <div className="overflow-y-auto flex-1 p-4">
          <p
            style={{ color: colors.textMuted }}
            className="text-[10px] uppercase tracking-widest font-medium mb-3"
          >
            Outliner
          </p>

          <input
            type="text"
            placeholder="—"
            style={{
              backgroundColor: colors.bgInput,
              borderColor: colors.borderSubtle,
              color: colors.textPrimary,
            }}
            className="w-full border rounded-md px-2 py-1 text-xs mb-4 focus:outline-none focus:border-zinc-500 transition-colors placeholder:text-zinc-600"
          />

          <div className="space-y-0.5">
            {Object.entries(boneStructure).map(([group, bones]) => (
              <div key={group}>
                <button
                  onClick={() => toggleBone(group)}
                  style={{
                    color: expandedBones[group] ? colors.textPrimary : colors.textSecondary,
                  }}
                  className="w-full flex items-center gap-1.5 px-2 py-1 text-xs hover:bg-zinc-800/30 rounded-sm transition-colors"
                >
                  {expandedBones[group] ? (
                    <ChevronDown className="w-3 h-3" />
                  ) : (
                    <ChevronRight className="w-3 h-3" />
                  )}
                  <span className="font-medium">{group}</span>
                </button>
                {expandedBones[group] && (
                  <div className="ml-4 space-y-0.5">
                    {bones.map((bone) => (
                      <button
                        key={bone}
                        onClick={() => setSelectedBone(bone)}
                        style={{
                          backgroundColor:
                            selectedBone === bone ? colors.bgInput : "transparent",
                          color:
                            selectedBone === bone ? colors.accent : colors.textSecondary,
                        }}
                        className="w-full text-left px-2 py-1 text-xs rounded-sm flex items-center justify-between hover:text-white transition-colors"
                      >
                        <span className="flex items-center gap-1">
                          <div
                            className="w-1.5 h-1.5 rounded-full"
                            style={{
                              backgroundColor:
                                selectedBone === bone ? colors.accent : colors.borderSubtle,
                            }}
                          />
                          {bone.replace(/_/g, " ")}
                        </span>
                        <button
                          onClick={(e) => toggleVisibility(bone, e)}
                          className="p-0.5 hover:bg-zinc-700/50 rounded"
                        >
                          {visibleBones[bone] ? (
                            <Eye className="w-3 h-3" />
                          ) : (
                            <EyeOff className="w-3 h-3" />
                          )}
                        </button>
                      </button>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>

          {/* Properties Section */}
          <div
            style={{ borderColor: colors.borderSubtle }}
            className="border-t mt-4 pt-4"
          >
            <p
              style={{ color: colors.textMuted }}
              className="text-[10px] uppercase tracking-widest font-medium mb-3"
            >
              Properties
            </p>
            <div className="space-y-2 text-[10px]">
              {["Position", "Rotation", "Scale"].map((prop) => (
                <div key={prop}>
                  <p style={{ color: colors.textMuted }} className="mb-1">
                    {prop}
                  </p>
                  <div className="grid grid-cols-3 gap-1">
                    {["X", "Y", "Z"].map((axis) => (
                      <div
                        key={axis}
                        style={{
                          backgroundColor: colors.bgInput,
                          borderColor: colors.borderSubtle,
                        }}
                        className="border rounded px-1 py-0.5 relative group"
                      >
                        <input
                          type="number"
                          placeholder="0"
                          style={{ color: colors.textPrimary }}
                          className="w-full bg-transparent text-xs focus:outline-none placeholder:text-zinc-700"
                        />
                        <span
                          style={{ color: axis === "X" ? "#ef5350" : axis === "Y" ? "#66bb6a" : "#42a5f5" }}
                          className="absolute right-1 top-0.5 text-[8px] opacity-40 group-hover:opacity-100"
                        >
                          {axis}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* Center - 3D Viewport */}
      <div style={{ backgroundColor: colors.editorBg }} className="flex-1 relative">
        <ThreeViewport />
        <div className="absolute top-4 right-4 flex gap-1">
          {[
            { icon: Grid3X3, label: "Grid" },
            { icon: Box, label: "Wireframe" },
            { icon: Wrench, label: "Axes" },
          ].map((tool, idx) => (
            <button
              key={idx}
              style={{ color: colors.textMuted }}
              className="w-7 h-7 rounded-md hover:bg-zinc-800/50 flex items-center justify-center transition-colors"
            >
              <tool.icon className="w-4 h-4" />
            </button>
          ))}
        </div>
        <div
          style={{ color: colors.textMuted }}
          className="absolute bottom-4 left-1/2 -translate-x-1/2 text-[10px]"
        >
          LMB orbit · scroll zoom · RMB pan
        </div>
      </div>

      {/* Right Sidebar - Texture & Properties */}
      <div
        style={{
          backgroundColor: colors.bgSurface,
          borderColor: colors.border,
        }}
        className="w-64 border-l flex flex-col"
      >
        <div className="overflow-y-auto flex-1 p-4 space-y-5">
          {/* Texture Canvas */}
          <div>
            <p
              style={{ color: colors.textMuted }}
              className="text-[10px] uppercase tracking-widest font-medium mb-3"
            >
              Texture
            </p>
            <canvas
              ref={textureCanvasRef}
              style={{
                backgroundColor: colors.bgInput,
                imageRendering: "pixelated",
              }}
              className="w-full border border-zinc-800 rounded-lg"
            />
          </div>

          {/* Color Palette */}
          <div>
            <p
              style={{ color: colors.textMuted }}
              className="text-[10px] uppercase tracking-widest font-medium mb-2"
            >
              Palette
            </p>
            <div className="flex gap-1 flex-wrap">
              {[
                "#8B7355",
                "#2d1f4e",
                "#7a6545",
                "#3d3d3d",
                "#5eead4",
                "#fafafa",
                "#ef4444",
                "#000000",
              ].map((color, idx) => (
                <button
                  key={idx}
                  style={{ backgroundColor: color }}
                  className="w-5 h-5 rounded-sm border border-zinc-700 hover:ring-1 hover:ring-zinc-400 hover:ring-offset-1 hover:ring-offset-zinc-900 transition-all"
                />
              ))}
            </div>
          </div>

          {/* Selected Cube */}
          <div>
            <p
              style={{ color: colors.textMuted }}
              className="text-[10px] uppercase tracking-widest font-medium mb-3"
            >
              Selected Cube
            </p>
            <div className="space-y-2 text-[10px]">
              {["Origin", "Size", "UV"].map((label) => (
                <div key={label}>
                  <p style={{ color: colors.textMuted }} className="mb-1">
                    {label}
                  </p>
                  <div className="grid grid-cols-3 gap-1">
                    {[0, 1, 2].map((i) => (
                      <input
                        key={i}
                        type="number"
                        placeholder="—"
                        style={{
                          backgroundColor: colors.bgInput,
                          borderColor: colors.borderSubtle,
                          color: colors.textPrimary,
                        }}
                        className="border rounded px-2 py-1 text-xs focus:outline-none focus:border-zinc-500 transition-colors placeholder:text-zinc-600"
                      />
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Bone Info */}
          <div>
            <p
              style={{ color: colors.textMuted }}
              className="text-[10px] uppercase tracking-widest font-medium mb-3"
            >
              Bone Info
            </p>
            <div className="space-y-1 text-xs">
              <div>
                <p style={{ color: colors.textMuted }}>Name</p>
                <p style={{ color: colors.textPrimary }}>{selectedBone}</p>
              </div>
              <div>
                <p style={{ color: colors.textMuted }}>Cubes</p>
                <p style={{ color: colors.textPrimary }}>3</p>
              </div>
              <div>
                <p style={{ color: colors.textMuted }}>Parent</p>
                <p style={{ color: colors.textPrimary }}>body</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Floating Toolbar */}
      <div
        style={{
          backgroundColor: colors.bgElevated,
          borderColor: colors.border,
        }}
        className="fixed bottom-4 left-1/2 -translate-x-1/2 border rounded-lg px-1.5 py-1 flex items-center gap-0.5 z-40"
      >
        {[MousePointer, Move, RotateCw, Maximize, Paintbrush, Eraser].map((Icon, idx) => (
          <button
            key={idx}
            style={{ color: colors.textSecondary }}
            className="w-7 h-7 rounded-md hover:text-white hover:bg-zinc-800 transition-colors flex items-center justify-center"
          >
            <Icon className="w-4 h-4" />
          </button>
        ))}

        <div style={{ backgroundColor: colors.border }} className="w-px h-4 mx-0.5" />

        {[Undo, Redo].map((Icon, idx) => (
          <button
            key={idx}
            style={{ color: colors.textSecondary }}
            className="w-7 h-7 rounded-md hover:text-white hover:bg-zinc-800 transition-colors flex items-center justify-center"
          >
            <Icon className="w-4 h-4" />
          </button>
        ))}

        <div style={{ backgroundColor: colors.border }} className="w-px h-4 mx-0.5" />

        <button
          style={{
            backgroundColor: colors.textPrimary,
            color: colors.bgBase,
          }}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-colors hover:bg-white"
        >
          <Download className="w-4 h-4" />
          Export Sheet
        </button>
      </div>
    </div>
  );
}

// Three.js Viewport Component
function ThreeViewport() {
  const containerRef = useRef(null);
  const rendererRef = useRef(null);
  const sceneRef = useRef(null);
  const cameraRef = useRef(null);
  const modelRef = useRef(null);
  const mouseDownRef = useRef(false);
  const mouseXRef = useRef(0);
  const mouseYRef = useRef(0);
  const rotationXRef = useRef(0);
  const rotationYRef = useRef(0);

  useEffect(() => {
    if (!containerRef.current) return;

    // Scene
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(colors.editorBg);
    sceneRef.current = scene;

    // Camera
    const width = containerRef.current.clientWidth;
    const height = containerRef.current.clientHeight;
    const camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000);
    camera.position.set(0, 1, 2.5);
    camera.lookAt(0, 1, 0);
    cameraRef.current = camera;

    // Renderer
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
    renderer.setSize(width, height);
    renderer.setPixelRatio(window.devicePixelRatio);
    containerRef.current.appendChild(renderer.domElement);
    rendererRef.current = renderer;

    // Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);
    const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
    directionalLight.position.set(5, 10, 7);
    scene.add(directionalLight);
    const bottomLight = new THREE.DirectionalLight(0xffffff, 0.2);
    bottomLight.position.set(0, -5, 0);
    scene.add(bottomLight);

    // Grid helper
    const gridHelper = new THREE.GridHelper(10, 10, colors.gridMajor, colors.gridMinor);
    gridHelper.position.y = -0.5;
    scene.add(gridHelper);

    // Create humanoid model
    const model = new THREE.Group();

    const createCube = (width, height, depth, x, y, z, color) => {
      const geometry = new THREE.BoxGeometry(width, height, depth);
      const material = new THREE.MeshLambertMaterial({ color });
      const mesh = new THREE.Mesh(geometry, material);
      mesh.position.set(x, y, z);
      return mesh;
    };

    const head = createCube(0.5, 0.625, 0.5, 0, 2.2, 0, 0x8b7355);
    const body = createCube(0.5, 0.75, 0.375, 0, 1.25, 0, 0x2d1f4e);
    const leftArm = createCube(0.25, 0.75, 0.25, -0.5, 1.25, 0, 0x8b7355);
    const rightArm = createCube(0.25, 0.75, 0.25, 0.5, 1.25, 0, 0x8b7355);
    const leftLeg = createCube(0.25, 0.75, 0.25, -0.2, 0.25, 0, 0x555555);
    const rightLeg = createCube(0.25, 0.75, 0.25, 0.2, 0.25, 0, 0x555555);

    model.add(head, body, leftArm, rightArm, leftLeg, rightLeg);
    scene.add(model);
    modelRef.current = model;

    // Mouse controls
    const onMouseDown = (e) => {
      mouseDownRef.current = true;
      mouseXRef.current = e.clientX;
      mouseYRef.current = e.clientY;
    };

    const onMouseMove = (e) => {
      if (!mouseDownRef.current) return;
      const deltaX = e.clientX - mouseXRef.current;
      const deltaY = e.clientY - mouseYRef.current;
      rotationYRef.current += deltaX * 0.005;
      rotationXRef.current += deltaY * 0.005;
      mouseXRef.current = e.clientX;
      mouseYRef.current = e.clientY;
    };

    const onMouseUp = () => {
      mouseDownRef.current = false;
    };

    const onWheel = (e) => {
      e.preventDefault();
      const zoom = e.deltaY > 0 ? 0.1 : -0.1;
      camera.position.z += zoom;
    };

    renderer.domElement.addEventListener("mousedown", onMouseDown);
    renderer.domElement.addEventListener("mousemove", onMouseMove);
    renderer.domElement.addEventListener("mouseup", onMouseUp);
    renderer.domElement.addEventListener("wheel", onWheel, { passive: false });

    // Animation loop
    const animate = () => {
      requestAnimationFrame(animate);
      model.rotation.x = rotationXRef.current;
      model.rotation.y = rotationYRef.current;
      renderer.render(scene, camera);
    };

    animate();

    // Cleanup
    return () => {
      renderer.domElement.removeEventListener("mousedown", onMouseDown);
      renderer.domElement.removeEventListener("mousemove", onMouseMove);
      renderer.domElement.removeEventListener("mouseup", onMouseUp);
      renderer.domElement.removeEventListener("wheel", onWheel);
      if (containerRef.current && renderer.domElement.parentNode === containerRef.current) {
        containerRef.current.removeChild(renderer.domElement);
      }
      renderer.dispose();
    };
  }, []);

  return <div ref={containerRef} className="w-full h-full" />;
}

// Gallery View Component
function GalleryView({ searchQuery, setSearchQuery, selectedFilter, setSelectedFilter }) {
  const filters = ["All", "Humanoid", "Quadruped", "Flying"];
  const mobData = [
    { name: "Evil Evoker", type: "Humanoid", bg: "#5b1d5a", color: "#c084fc", Silhouette: EvokerSilhouette, bones: 14 },
    { name: "Armored Zombie", type: "Humanoid", bg: "#1a3a2e", color: "#22c55e", Silhouette: ZombieSilhouette, bones: 12 },
    { name: "Iron Sentinel", type: "Humanoid", bg: "#2a2a32", color: "#a1a1aa", Silhouette: SentinelSilhouette, bones: 16 },
    { name: "Nether Phantom", type: "Flying", bg: "#5a1a1a", color: "#ef4444", Silhouette: PhantomSilhouette, bones: 8 },
    { name: "Blaze Knight", type: "Humanoid", bg: "#5a3a0f", color: "#f59e0b", Silhouette: EvokerSilhouette, bones: 14 },
    { name: "Ender Watcher", type: "Humanoid", bg: "#2a1a4a", color: "#818cf8", Silhouette: ZombieSilhouette, bones: 10 },
    { name: "Cave Spider", type: "Quadruped", bg: "#3a3a3a", color: "#78716c", Silhouette: SentinelSilhouette, bones: 9 },
    { name: "Frost Wraith", type: "Flying", bg: "#0a2a3a", color: "#67e8f9", Silhouette: PhantomSilhouette, bones: 6 },
    { name: "Magma Crawler", type: "Quadruped", bg: "#5a2a0a", color: "#fb923c", Silhouette: EvokerSilhouette, bones: 11 },
  ];

  const filtered = mobData.filter(
    (mob) =>
      (selectedFilter === "All" || mob.type === selectedFilter) &&
      mob.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div style={{ backgroundColor: colors.bgBase }} className="px-12 py-8">
      {/* Header */}
      <div className="mb-8">
        <p
          style={{ color: colors.textMuted }}
          className="text-xs uppercase tracking-widest font-medium mb-2"
        >
          Model Library
        </p>
        <h1 style={{ color: colors.textPrimary }} className="text-3xl font-light tracking-tight mb-2">
          {filtered.length} entities
        </h1>
      </div>

      {/* Search Bar */}
      <div className="relative mb-6">
        <Search
          className="absolute left-3 top-2.5 w-4 h-4"
          style={{ color: colors.textMuted }}
        />
        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="—"
          style={{
            backgroundColor: colors.bgInput,
            borderColor: colors.borderSubtle,
            color: colors.textPrimary,
          }}
          className="w-full pl-10 pr-4 py-2 border rounded-lg text-sm focus:outline-none focus:border-zinc-500 transition-colors placeholder:text-zinc-600"
        />
      </div>

      {/* Filters */}
      <div className="flex gap-2 mb-8 flex-wrap">
        {filters.map((filter) => (
          <button
            key={filter}
            onClick={() => setSelectedFilter(filter)}
            style={{
              backgroundColor:
                selectedFilter === filter ? colors.bgInput : "transparent",
              color:
                selectedFilter === filter ? colors.textPrimary : colors.textSecondary,
              borderColor:
                selectedFilter === filter ? colors.borderHover : colors.borderSubtle,
            }}
            className="text-sm px-3 py-1.5 rounded-lg border transition-colors hover:border-zinc-600"
          >
            {filter}
          </button>
        ))}
      </div>

      {/* Gallery Grid */}
      <div className="grid grid-cols-3 gap-6">
        {filtered.map((mob, idx) => (
          <div
            key={idx}
            style={{
              backgroundColor: colors.bgElevated,
              borderColor: colors.borderSubtle,
            }}
            className="border rounded-lg overflow-hidden hover:border-zinc-700 transition-colors group"
          >
            <div
              style={{ backgroundColor: mob.bg }}
              className="w-full h-40 flex items-center justify-center relative overflow-hidden"
            >
              <div className="w-20 h-20" style={{ color: mob.color }}>
                <mob.Silhouette color={mob.color} />
              </div>
            </div>
            <div className="p-4">
              <h3 style={{ color: colors.textPrimary }} className="text-sm font-medium mb-2">
                {mob.name}
              </h3>
              <div className="flex items-center justify-between text-xs">
                <p style={{ color: colors.textMuted }}>{mob.type}</p>
                <p style={{ color: colors.textMuted }}>{mob.bones} bones</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      {filtered.length === 0 && (
        <div className="text-center py-16">
          <Box className="w-12 h-12 mx-auto mb-4" style={{ color: colors.textMuted }} />
          <p style={{ color: colors.textMuted }} className="text-sm">
            No models found
          </p>
        </div>
      )}
    </div>
  );
}
