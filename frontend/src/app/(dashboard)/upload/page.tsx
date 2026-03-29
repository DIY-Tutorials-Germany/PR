"use client";

import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import UploadDropzone from "@/components/UploadDropzone";
import { createAnalysis, uploadFile } from "@/lib/api/analysis";
import { createProject, listProjects } from "@/lib/api/projects";
import type { ProjectResponse } from "@/lib/api/types";

export default function UploadPage() {
  const router = useRouter();
  const [projects, setProjects] = useState<ProjectResponse[]>([]);
  const [selectedProject, setSelectedProject] = useState<string>("");
  const [newProjectName, setNewProjectName] = useState("");
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    listProjects()
      .then((p) => {
        setProjects(p);
        if (p.length > 0) setSelectedProject(p[0].id);
      })
      .catch(() => {});
  }, []);

  const handleFileSelect = async (file: File) => {
    setError("");
    setIsUploading(true);

    try {
      // Create project if needed
      let projectId = selectedProject;
      if (!projectId && newProjectName) {
        const project = await createProject(newProjectName);
        projectId = project.id;
      } else if (!projectId) {
        const project = await createProject(file.name.replace(/\.[^.]+$/, ""));
        projectId = project.id;
      }

      // Upload file
      const upload = await uploadFile(file);

      // Trigger analysis
      const analysis = await createAnalysis(
        projectId,
        upload.content_type,
        upload.file_url
      );

      router.push(`/analysis/${analysis.id}`);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Upload failed. Please try again."
      );
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div>
      <h1 className="text-2xl font-bold mb-2">Upload Content</h1>
      <p className="text-text-secondary text-sm mb-8">
        Upload a video, audio file, or text document for cognitive analysis.
      </p>

      {/* Project selector */}
      <div className="mb-6">
        <label className="block text-sm text-text-secondary mb-2">
          Project
        </label>
        <div className="flex gap-3">
          <select
            value={selectedProject}
            onChange={(e) => setSelectedProject(e.target.value)}
            className="flex-1 px-4 py-2.5 bg-bg-primary border border-white/10 rounded-lg text-text-primary focus:outline-none focus:border-accent text-sm"
          >
            <option value="">Create new project</option>
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
          {!selectedProject && (
            <input
              type="text"
              value={newProjectName}
              onChange={(e) => setNewProjectName(e.target.value)}
              placeholder="New project name"
              className="flex-1 px-4 py-2.5 bg-bg-primary border border-white/10 rounded-lg text-text-primary focus:outline-none focus:border-accent text-sm"
            />
          )}
        </div>
      </div>

      {/* Upload zone */}
      <UploadDropzone onFileSelect={handleFileSelect} isUploading={isUploading} />

      {error && (
        <p className="text-red-400 text-sm mt-4">{error}</p>
      )}
    </div>
  );
}
