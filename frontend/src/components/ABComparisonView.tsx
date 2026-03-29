"use client";

import type { MetricComparison } from "@/lib/api/types";
import { getScoreColor } from "@/lib/utils";

interface ABComparisonViewProps {
  comparisons: MetricComparison[];
  winner: "a" | "b" | null;
}

const METRIC_LABELS: Record<string, string> = {
  attention: "Attention",
  emotion: "Emotion",
  memory: "Memory",
  cognitive_load: "Cognitive Load",
  decision: "Decision Intent",
};

export default function ABComparisonView({
  comparisons,
  winner,
}: ABComparisonViewProps) {
  return (
    <div className="glass-card p-6">
      <div className="flex items-center justify-between mb-6">
        <h3 className="text-sm font-medium text-text-secondary uppercase tracking-wider">
          A/B Comparison
        </h3>
        {winner && (
          <span className="px-3 py-1 bg-accent/20 text-accent rounded-full text-sm font-medium">
            Winner: Version {winner.toUpperCase()}
          </span>
        )}
      </div>

      <div className="space-y-4">
        {comparisons.map((comp) => {
          const label = METRIC_LABELS[comp.metric] ?? comp.metric;
          const isLowerBetter = comp.metric === "cognitive_load";
          return (
            <div key={comp.metric} className="space-y-1">
              <div className="flex justify-between text-xs text-text-secondary">
                <span>{label}</span>
                <span className="font-mono">
                  {comp.difference.toFixed(1)} pts
                </span>
              </div>
              <div className="flex gap-2 items-center">
                <div className="flex-1">
                  <div className="flex justify-between text-xs mb-1">
                    <span
                      className={
                        comp.winner === "a" ? "text-accent" : "text-text-secondary"
                      }
                    >
                      A: {comp.score_a.toFixed(0)}
                    </span>
                  </div>
                  <div className="h-2 bg-bg-primary rounded-full overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{
                        width: `${comp.score_a}%`,
                        backgroundColor: getScoreColor(
                          isLowerBetter ? 100 - comp.score_a : comp.score_a
                        ),
                      }}
                    />
                  </div>
                </div>
                <span className="text-xs text-text-secondary w-6 text-center">
                  vs
                </span>
                <div className="flex-1">
                  <div className="flex justify-between text-xs mb-1">
                    <span
                      className={
                        comp.winner === "b" ? "text-accent" : "text-text-secondary"
                      }
                    >
                      B: {comp.score_b.toFixed(0)}
                    </span>
                  </div>
                  <div className="h-2 bg-bg-primary rounded-full overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{
                        width: `${comp.score_b}%`,
                        backgroundColor: getScoreColor(
                          isLowerBetter ? 100 - comp.score_b : comp.score_b
                        ),
                      }}
                    />
                  </div>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
