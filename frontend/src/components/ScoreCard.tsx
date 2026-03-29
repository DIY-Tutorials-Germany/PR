"use client";

import { getScoreColor } from "@/lib/utils";

interface ScoreCardProps {
  label: string;
  score: number;
  icon?: string;
  delta?: number;
}

export default function ScoreCard({ label, score, delta }: ScoreCardProps) {
  const color = getScoreColor(score);
  const circumference = 2 * Math.PI * 40;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className="glass-card p-6 flex flex-col items-center gap-3 score-glow">
      <div className="relative w-24 h-24">
        <svg className="w-24 h-24 -rotate-90" viewBox="0 0 100 100">
          <circle
            cx="50"
            cy="50"
            r="40"
            fill="none"
            stroke="rgba(255,255,255,0.1)"
            strokeWidth="8"
          />
          <circle
            cx="50"
            cy="50"
            r="40"
            fill="none"
            stroke={color}
            strokeWidth="8"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            className="transition-all duration-1000"
          />
        </svg>
        <div className="absolute inset-0 flex items-center justify-center">
          <span className="text-2xl font-mono font-bold" style={{ color }}>
            {Math.round(score)}
          </span>
        </div>
      </div>
      <span className="text-sm text-text-secondary uppercase tracking-wider">
        {label}
      </span>
      {delta !== undefined && (
        <span
          className={`text-xs font-mono ${delta >= 0 ? "text-green-400" : "text-red-400"}`}
        >
          {delta >= 0 ? "+" : ""}
          {delta.toFixed(1)}%
        </span>
      )}
    </div>
  );
}
