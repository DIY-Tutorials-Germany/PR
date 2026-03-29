"use client";

import { formatTimestamp, getSeverityColor } from "@/lib/utils";
import type { Recommendation } from "@/lib/api/types";

interface RecommendationListProps {
  recommendations: Recommendation[];
}

export default function RecommendationList({
  recommendations,
}: RecommendationListProps) {
  return (
    <div className="glass-card p-6">
      <h3 className="text-sm font-medium text-text-secondary mb-4 uppercase tracking-wider">
        Recommendations
      </h3>
      <div className="space-y-3">
        {recommendations.length === 0 ? (
          <p className="text-text-secondary text-sm">
            No recommendations — your content scores well across all metrics.
          </p>
        ) : (
          recommendations.map((rec, i) => (
            <div
              key={i}
              className="border border-white/5 rounded-lg p-4 bg-bg-secondary/50"
            >
              <div className="flex items-start gap-3">
                <span
                  className={`inline-block px-2 py-0.5 text-xs font-medium rounded border ${getSeverityColor(rec.severity)}`}
                >
                  {rec.severity}
                </span>
                <div className="flex-1">
                  <h4 className="text-sm font-medium text-text-primary">
                    {rec.title}
                  </h4>
                  <p className="text-xs text-text-secondary mt-1">
                    {rec.description}
                  </p>
                  {rec.timestamp_ms !== undefined && (
                    <span className="inline-block mt-2 text-xs text-accent font-mono">
                      @ {formatTimestamp(rec.timestamp_ms)}
                    </span>
                  )}
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
}
