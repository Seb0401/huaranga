import type { NextConfig } from "next";

// En desarrollo, /api/py/* se reenvía a uvicorn (npm run dev:py). En Vercel lo atiende la función Python.
const nextConfig: NextConfig = {
  async rewrites() {
    if (process.env.NODE_ENV !== "development") return [];
    return [{ source: "/api/py/:path*", destination: "http://127.0.0.1:8000/api/py/:path*" }];
  },
};

export default nextConfig;
