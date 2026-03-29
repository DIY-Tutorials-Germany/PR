"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { listAnalyses } from "@/lib/api/analysis";
import { listProjects } from "@/lib/api/projects";
import type { AnalysisResponse, ProjectResponse } from "@/lib/api/types";

export default function DashboardPage() {
  const [analyses, setAnalyses] = useState<AnalysisResponse[]>([]);
  const [projects, setProjects] = useState<ProjectResponse[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      try {
        const [a, p] = await Promise.all([listAnalyses(), listProjects()]);
        setAnalyses(a);
        setProjects(p);
      } catch {
        // Not authenticated or error
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-2 border-accent border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  const completedCount = analyses.filter(
    (a) => a.status === "completed"
  ).length;

  return (
    <div>
      <h1 className="text-2xl font-bold mb-6">Dashboard</h1>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        <div className="glass-card p-5">
          <div className="text-2xl font-bold font-mono">{projects.length}</div>
          <div className="text-sm text-text-secondary">Projects</div>
        </div>
        <div className="glass-card p-5">
          <div className="text-2xl font-bold font-mono">{analyses.length}</div>
          <div className="text-sm text-text-secondary">Total Analyses</div>
        </div>
        <div className="glass-card p-5">
          <div className="text-2xl font-bold font-mono text-green-400">
            {completedCount}
          </div>
          <div className="text-sm text-text-secondary">Completed</div>
        </div>
      </div>

      {/* Quick actions */}
      <div className="flex gap-4 mb-8">
        <Link
          href="/upload"
          className="bg-accent hover:bg-accent-hover text-white px-6 py-2.5 rounded-lg font-medium transition text-sm"
        >
          New Analysis
        </Link>
      </div>

      {/* Recent analyses */}
      <h2 className="text-lg font-semibold mb-4">Recent Analyses</h2>
      {analyses.length === 0 ? (
        <div className="glass-card p-8 text-center">
          <p className="text-text-secondary">
            No analyses yet.{" "}
            <Link href="/upload" className="text-accent hover:underline">
              Upload your first content
            </Link>{" "}
            to get started.
          </p>
        </div>
      ) : (
        <div className="space-y-2">
          {analyses.slice(0, 10).map((analysis) => (
            <Link
              key={analysis.id}
              href={`/analysis/${analysis.id}`}
              className="glass-card p-4 flex items-center justify-between hover:border-accent/30 transition block"
            >
              <div>
                <span className="text-sm font-medium">
                  {analysis.original_filename || analysis.content_type}
                </span>
                <span className="text-xs text-text-secondary ml-3">
                  {new Date(analysis.created_at).toLocaleDateString()}
                </span>
              </div>
              <span
                className={`text-xs px-2 py-0.5 rounded ${
                  analysis.status === "completed"
                    ? "bg-green-500/20 text-green-400"
                    : analysis.status === "failed"
                      ? "bg-red-500/20 text-red-400"
                      : "bg-yellow-500/20 text-yellow-400"
                }`}
              >
                {analysis.status}
              </span>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
