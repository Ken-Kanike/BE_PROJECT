import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

import { IRCTCAppShell } from "@/components/layout/IRCTCAppShell";

export const viewport: Viewport = {
  themeColor: "#213d77",
  width: "device-width",
  initialScale: 1,
  maximumScale: 1,
};

export const metadata: Metadata = {
  title: "IRCTC Official Portal — Indian Railways Multi-Agent AI System",
  description: "Official Indian Railways reservation, PNR tracking, live GPS running status, and multilingual AI Copilot.",
  manifest: "/manifest.json",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <head>
        <link rel="manifest" href="/manifest.json" />
        <link rel="icon" href="/favicon.ico" />
      </head>
      <body>
        <IRCTCAppShell>
          {children}
        </IRCTCAppShell>
      </body>
    </html>
  );
}

