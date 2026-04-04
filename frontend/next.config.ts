import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Enable React Strict Mode for better development experience
  reactStrictMode: true,
  
  // Production optimizations
  poweredByHeader: false,
  
  // Image optimization (if needed in future)
  images: {
    domains: [],
  },
  
  // Environment variables that should be available at build time
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  },
  
  // Experimental features
  experimental: {
    // Enable optimizations
  },
};

export default nextConfig;
