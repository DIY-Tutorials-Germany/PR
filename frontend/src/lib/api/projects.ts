import { fetcher } from "./client";
import type { ProjectResponse } from "./types";

export async function createProject(
  name: string,
  description?: string
): Promise<ProjectResponse> {
  return fetcher<ProjectResponse>("/projects/", {
    method: "POST",
    body: JSON.stringify({ name, description }),
  });
}

export async function listProjects(): Promise<ProjectResponse[]> {
  return fetcher<ProjectResponse[]>("/projects/");
}

export async function getProject(id: string): Promise<ProjectResponse> {
  return fetcher<ProjectResponse>(`/projects/${id}`);
}

export async function deleteProject(id: string): Promise<void> {
  await fetcher(`/projects/${id}`, { method: "DELETE" });
}
