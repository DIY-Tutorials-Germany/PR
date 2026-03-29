"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { getAnalysis, getAnalysisResults } from "@/lib/api/analysis";
import type { AnalysisResponse, AnalysisResultResponse } from "@/lib/api/types";

export function useAnalysisPolling(analysisId: string) {
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [results, setResults] = useState<AnalysisResultResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const intervalRef = useRef<NodeJS.Timeout | null>(null);

  const poll = useCallback(async () => {
    try {
      const data = await getAnalysis(analysisId);
      setAnalysis(data);

      if (data.status === "completed") {
        const resultData = await getAnalysisResults(analysisId);
        setResults(resultData);
        if (intervalRef.current) {
          clearInterval(intervalRef.current);
          intervalRef.current = null;
        }
      } else if (data.status === "failed") {
        setError("Analysis failed. Please try again.");
        if (intervalRef.current) {
          clearInterval(intervalRef.current);
          intervalRef.current = null;
        }
      }
    } catch {
      setError("Failed to fetch analysis status.");
    }
  }, [analysisId]);

  useEffect(() => {
    poll();
    intervalRef.current = setInterval(poll, 2000);
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [poll]);

  return { analysis, results, error };
}
