"use client";

import { useState } from "react";
import type { RegionActivation } from "@/lib/api/types";

interface BrainHeatmapProps {
  regions: RegionActivation[];
}

const REGION_DISPLAY: Record<
  string,
  { label: string; x: number; y: number; width: number; height: number }
> = {
  prefrontal_cortex: { label: "Prefrontal Cortex", x: 60, y: 30, width: 80, height: 50 },
  anterior_cingulate: { label: "Anterior Cingulate", x: 70, y: 85, width: 60, height: 40 },
  visual_cortex: { label: "Visual Cortex", x: 55, y: 200, width: 90, height: 45 },
  auditory_cortex: { label: "Auditory Cortex", x: 155, y: 110, width: 50, height: 40 },
  temporal_lobe: { label: "Temporal Lobe", x: 145, y: 155, width: 65, height: 40 },
  amygdala: { label: "Amygdala", x: 85, y: 130, width: 35, height: 30 },
  hippocampus: { label: "Hippocampus", x: 70, y: 160, width: 55, height: 30 },
};

function getHeatColor(activation: number): string {
  if (activation >= 70) return "rgba(108, 99, 255, 0.8)";
  if (activation >= 50) return "rgba(108, 99, 255, 0.5)";
  if (activation >= 30) return "rgba(108, 99, 255, 0.3)";
  return "rgba(108, 99, 255, 0.15)";
}

export default function BrainHeatmap({ regions }: BrainHeatmapProps) {
  const [hoveredRegion, setHoveredRegion] = useState<string | null>(null);

  const regionMap = new Map(regions.map((r) => [r.region, r.activation]));

  return (
    <div className="glass-card p-6">
      <h3 className="text-sm font-medium text-text-secondary mb-4 uppercase tracking-wider">
        Brain Region Activations
      </h3>
      <div className="relative">
        <svg viewBox="0 0 220 270" className="w-full max-w-[300px] mx-auto">
          {/* Brain outline */}
          <ellipse
            cx="110"
            cy="135"
            rx="95"
            ry="120"
            fill="rgba(26, 26, 46, 0.8)"
            stroke="rgba(108, 99, 255, 0.3)"
            strokeWidth="1.5"
          />
          {/* Brain midline */}
          <line
            x1="110"
            y1="15"
            x2="110"
            y2="255"
            stroke="rgba(108, 99, 255, 0.15)"
            strokeWidth="1"
            strokeDasharray="4"
          />

          {/* Regions */}
          {Object.entries(REGION_DISPLAY).map(([key, pos]) => {
            const activation = regionMap.get(key) ?? 0;
            const isHovered = hoveredRegion === key;
            return (
              <g
                key={key}
                onMouseEnter={() => setHoveredRegion(key)}
                onMouseLeave={() => setHoveredRegion(null)}
                className="cursor-pointer"
              >
                <rect
                  x={pos.x}
                  y={pos.y}
                  width={pos.width}
                  height={pos.height}
                  rx={8}
                  fill={getHeatColor(activation)}
                  stroke={
                    isHovered
                      ? "rgba(108, 99, 255, 1)"
                      : "rgba(108, 99, 255, 0.3)"
                  }
                  strokeWidth={isHovered ? 2 : 1}
                  className="transition-all duration-200"
                />
                <text
                  x={pos.x + pos.width / 2}
                  y={pos.y + pos.height / 2 - 4}
                  textAnchor="middle"
                  fill="#E0E0E0"
                  fontSize="7"
                  fontWeight="500"
                >
                  {pos.label}
                </text>
                <text
                  x={pos.x + pos.width / 2}
                  y={pos.y + pos.height / 2 + 8}
                  textAnchor="middle"
                  fill="#6C63FF"
                  fontSize="9"
                  fontWeight="bold"
                  fontFamily="monospace"
                >
                  {activation.toFixed(0)}%
                </text>
              </g>
            );
          })}
        </svg>

        {hoveredRegion && (
          <div className="absolute bottom-0 left-0 right-0 text-center text-xs text-text-secondary">
            {REGION_DISPLAY[hoveredRegion]?.label}:{" "}
            <span className="text-accent font-mono">
              {(regionMap.get(hoveredRegion) ?? 0).toFixed(1)}%
            </span>
          </div>
        )}
      </div>
    </div>
  );
}
