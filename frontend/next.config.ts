import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  cacheComponents: true,
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
  // Pages from older versions of FlowMind send visitors to the closest new tab.
  async redirects() {
    return [
      { source: "/assignments", destination: "/notes", permanent: false },
      { source: "/tasks", destination: "/notes", permanent: false },
      { source: "/topics", destination: "/notes", permanent: false },
      { source: "/plan", destination: "/progress", permanent: false },
      { source: "/workflow", destination: "/progress", permanent: false },
      { source: "/path", destination: "/progress", permanent: false },
      { source: "/graph", destination: "/progress", permanent: false },
      { source: "/scheduler", destination: "/progress", permanent: false },
    ];
  },
};

export default nextConfig;
