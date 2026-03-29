"use client";

import { useCallback, useState } from "react";
import { useDropzone } from "react-dropzone";

interface UploadDropzoneProps {
  onFileSelect: (file: File) => void;
  isUploading?: boolean;
}

const ACCEPTED_TYPES = {
  "video/*": [".mp4", ".mov", ".avi", ".mkv", ".webm"],
  "audio/*": [".mp3", ".wav", ".ogg", ".m4a"],
  "text/plain": [".txt"],
  "application/pdf": [".pdf"],
  "image/*": [".jpg", ".jpeg", ".png", ".gif", ".webp"],
};

export default function UploadDropzone({
  onFileSelect,
  isUploading,
}: UploadDropzoneProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);

  const onDrop = useCallback(
    (acceptedFiles: File[]) => {
      if (acceptedFiles.length > 0) {
        const file = acceptedFiles[0];
        setSelectedFile(file);
        onFileSelect(file);
      }
    },
    [onFileSelect]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: ACCEPTED_TYPES,
    maxFiles: 1,
    disabled: isUploading,
  });

  return (
    <div
      {...getRootProps()}
      className={`
        border-2 border-dashed rounded-xl p-12 text-center cursor-pointer
        transition-all duration-200
        ${isDragActive
          ? "border-accent bg-accent/10"
          : "border-white/10 hover:border-accent/50 hover:bg-accent/5"
        }
        ${isUploading ? "opacity-50 cursor-not-allowed" : ""}
      `}
    >
      <input {...getInputProps()} />
      <div className="flex flex-col items-center gap-4">
        <div className="w-16 h-16 rounded-full bg-accent/10 flex items-center justify-center">
          <svg
            className="w-8 h-8 text-accent"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
            />
          </svg>
        </div>
        {selectedFile ? (
          <div>
            <p className="text-text-primary font-medium">{selectedFile.name}</p>
            <p className="text-xs text-text-secondary mt-1">
              {(selectedFile.size / (1024 * 1024)).toFixed(1)} MB
            </p>
          </div>
        ) : (
          <div>
            <p className="text-text-primary font-medium">
              {isDragActive ? "Drop your file here" : "Drag & drop your content"}
            </p>
            <p className="text-xs text-text-secondary mt-1">
              Video, audio, text, or image files supported
            </p>
          </div>
        )}
        {isUploading && (
          <div className="flex items-center gap-2 text-accent text-sm">
            <div className="w-4 h-4 border-2 border-accent border-t-transparent rounded-full animate-spin" />
            Uploading & analyzing...
          </div>
        )}
      </div>
    </div>
  );
}
