import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Truth Verifier | Multi-Agent AI Protocol",
  description: "Advanced multi-agent truth verification system that extracts claims, scrutinizes reasoning through adversarial debate, and validates with grounded evidence.",
  keywords: ["AI", "truth verification", "multi-agent", "fact checking", "evidence-based"],
  authors: [{ name: "Truth Verifier Team" }],
  openGraph: {
    title: "Truth Verifier | Multi-Agent AI Protocol",
    description: "Verify truth with adversarial AI reasoning",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
