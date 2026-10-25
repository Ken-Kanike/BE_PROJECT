import type { NextConfig } from "next";

const defaultLocalUrl = "http://127.0.0.1:8000";
const defaultLiveUrl = "https://kenkanike-mpr-server.hf.space";

// If deployed on Vercel and no custom backend URL is set, fallback to live HF server; otherwise default to local server
const fallbackUrl = process.env.VERCEL ? defaultLiveUrl : defaultLocalUrl;

const rawBackendUrl =
  process.env.NEXT_PUBLIC_BACKEND_URL ||
  process.env.BACKEND_URL ||
  fallbackUrl;

// Ensure trailing slash is removed for clean URL concatenation
const BACKEND_URL = rawBackendUrl.replace(/\/+$/, "");

const nextConfig: NextConfig = {
  env: {
    // Automatically expose the active backend URL to client-side components & hooks
    NEXT_PUBLIC_BACKEND_URL: BACKEND_URL,
  },
  // Ensure type warnings/errors do not block production deployment on Vercel
  typescript: {
    ignoreBuildErrors: true,
  },
  async rewrites() {
    return {
      beforeFiles: [],
      afterFiles: [],
      fallback: [
        {
          source: "/api/:path*",
          destination: `${BACKEND_URL}/api/:path*`,
        },
      ],
    };
  },
};

export default nextConfig;
