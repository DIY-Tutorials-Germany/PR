"use client";

import Link from "next/link";
import { useAuth } from "@/hooks/useAuth";

export default function Navbar() {
  const { user, logout } = useAuth();

  return (
    <nav className="border-b border-white/5 bg-bg-secondary/80 backdrop-blur-md sticky top-0 z-50">
      <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2">
          <div className="w-7 h-7 rounded-lg bg-accent flex items-center justify-center">
            <span className="text-white text-xs font-bold">N</span>
          </div>
          <span className="font-semibold text-text-primary">Neurolytics</span>
        </Link>

        <div className="flex items-center gap-6">
          {user ? (
            <>
              <Link
                href="/dashboard"
                className="text-sm text-text-secondary hover:text-text-primary transition"
              >
                Dashboard
              </Link>
              <Link
                href="/upload"
                className="text-sm text-text-secondary hover:text-text-primary transition"
              >
                Upload
              </Link>
              <div className="flex items-center gap-3">
                <span className="text-xs text-text-secondary">
                  {user.full_name}
                </span>
                <button
                  onClick={logout}
                  className="text-xs text-text-secondary hover:text-red-400 transition"
                >
                  Logout
                </button>
              </div>
            </>
          ) : (
            <>
              <Link
                href="/login"
                className="text-sm text-text-secondary hover:text-text-primary transition"
              >
                Login
              </Link>
              <Link
                href="/register"
                className="text-sm bg-accent hover:bg-accent-hover text-white px-4 py-1.5 rounded-lg transition"
              >
                Get Started
              </Link>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
