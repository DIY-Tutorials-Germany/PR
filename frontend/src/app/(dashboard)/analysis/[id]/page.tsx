"use client";

import { useParams } from "next/navigation";
import BrainHeatmap from "@/components/BrainHeatmap";
import RecommendationList from "@/components/RecommendationList";
import ScoreCard from "@/components/ScoreCard";
import TimelineChart from "@/components/TimelineChart";
import { useAnalysisPolling } from "@/hooks/useAnalysis";

export default function AnalysisResultPage() {
  const params = useParams();
  const analysisId = params.id as string;
  const { analysis, results, error } = useAnalysisPolling(analysisId);

  if (error) {
    return (
      <div className="glass-card p-8 text-center">
        <p className="text-red-400">{error}</p>
      </div>
    );
  }

  if (!analysis) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-2 border-accent border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  // Status bar while processing
  if (analysis.status !== "completed" || !results) {
    return (
      <div className="max-w-lg mx-auto mt-20">
        <div className="glass-card p-8 text-center">
          <div className="w-12 h-12 border-2 border-accent border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <h2 className="text-lg font-semibold mb-2">
            {analysis.status === "pending"
              ? "Queued for analysis..."
              : "Running cognitive simulation..."}
          </h2>
          <p className="text-text-secondary text-sm">
            Our AI neural response model is processing your content. This
            typically takes 30-60 seconds.
          </p>
          <div className="mt-4">
            <span
              className={`inline-block px-3 py-1 text-xs rounded-full ${
                analysis.status === "pending"
                  ? "bg-yellow-500/20 text-yellow-400"
                  : "bg-accent/20 text-accent"
              }`}
            >
              {analysis.status}
            </span>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Analysis Results</h1>
        <p className="text-text-secondary text-sm mt-1">
          {analysis.original_filename || analysis.content_type} &middot;{" "}
          {new Date(analysis.created_at).toLocaleString()}
        </p>
      </div>

      {/* Score cards */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-6">
        <ScoreCard label="Attention" score={results.scores.attention} />
        <ScoreCard label="Emotion" score={results.scores.emotion} />
        <ScoreCard label="Memory" score={results.scores.memory} />
        <ScoreCard label="Cog. Load" score={results.scores.cognitive_load} />
        <ScoreCard label="Decision" score={results.scores.decision} />
      </div>

      {/* Main panels */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-6">
        {/* Brain heatmap */}
        <div className="lg:col-span-1">
          <BrainHeatmap regions={results.brain_region_activations} />
        </div>

        {/* Timeline chart */}
        <div className="lg:col-span-2">
          <TimelineChart
            data={results.timeline}
            peaks={results.peaks}
            height={350}
          />
        </div>
      </div>

      {/* Recommendations */}
      <RecommendationList recommendations={results.recommendations} />
    </div>
  );
}
