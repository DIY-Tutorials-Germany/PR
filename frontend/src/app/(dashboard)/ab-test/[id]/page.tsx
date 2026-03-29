"use client";

import { useParams } from "next/navigation";
import { useEffect, useState } from "react";
import ABComparisonView from "@/components/ABComparisonView";
import { fetcher } from "@/lib/api/client";
import type { ABTestResponse } from "@/lib/api/types";

export default function ABTestPage() {
  const params = useParams();
  const id = params.id as string;
  const [abTest, setAbTest] = useState<ABTestResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetcher<ABTestResponse>(`/ab-tests/${id}`)
      .then(setAbTest)
      .catch(() => setError("Failed to load A/B test."));
  }, [id]);

  if (error) {
    return (
      <div className="glass-card p-8 text-center">
        <p className="text-red-400">{error}</p>
      </div>
    );
  }

  if (!abTest) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-2 border-accent border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">{abTest.name}</h1>
        <p className="text-text-secondary text-sm mt-1">
          A/B Comparison &middot;{" "}
          {new Date(abTest.created_at).toLocaleString()}
        </p>
      </div>

      <ABComparisonView
        comparisons={abTest.comparisons}
        winner={abTest.winner}
      />

      {abTest.winner && (
        <div className="glass-card p-6 mt-6 text-center">
          <p className="text-lg">
            <span className="text-accent font-semibold">
              Version {abTest.winner.toUpperCase()}
            </span>{" "}
            wins the cognitive comparison.
          </p>
          <p className="text-text-secondary text-sm mt-2">
            Based on predicted attention, emotion, memory encoding, cognitive
            load, and decision intent scores.
          </p>
        </div>
      )}
    </div>
  );
}
