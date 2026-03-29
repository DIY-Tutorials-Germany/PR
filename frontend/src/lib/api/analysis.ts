import { fetcher } from "./client";
import type {
  AnalysisResponse,
  AnalysisResultResponse,
  UploadResponse,
} from "./types";

export async function uploadFile(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  return fetcher<UploadResponse>("/upload/", {
    method: "POST",
    body: formData,
  });
}

export async function createAnalysis(
  projectId: string,
  contentType: string,
  fileUrl: string
): Promise<AnalysisResponse> {
  return fetcher<AnalysisResponse>("/analysis/", {
    method: "POST",
    body: JSON.stringify({
      project_id: projectId,
      content_type: contentType,
      file_url: fileUrl,
    }),
  });
}

export async function getAnalysis(id: string): Promise<AnalysisResponse> {
  return fetcher<AnalysisResponse>(`/analysis/${id}`);
}

export async function getAnalysisResults(
  id: string
): Promise<AnalysisResultResponse> {
  return fetcher<AnalysisResultResponse>(`/analysis/${id}/results`);
}

export async function listAnalyses(
  projectId?: string
): Promise<AnalysisResponse[]> {
  const params = projectId ? `?project_id=${projectId}` : "";
  return fetcher<AnalysisResponse[]>(`/analysis/${params}`);
}
