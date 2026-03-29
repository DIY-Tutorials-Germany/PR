import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Neurolytics — Predictive Cognitive Simulation",
  description:
    "Predict how content performs in the human brain before you spend a single euro. AI-powered neuromarketing insights.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-bg-primary text-text-primary antialiased">
        {children}
      </body>
    </html>
  );
}
