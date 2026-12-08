import type { Metadata } from "next";
import { Fraunces, Geist, Geist_Mono } from "next/font/google";
import { Shell } from "@/components/Shell";
import { DEFAULT_THEME, THEME_INIT_SCRIPT } from "@/lib/theme-config";
import "./globals.css";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });
// Serif for headings: gives FlowMind its "printed study notes" feel.
const fraunces = Fraunces({ variable: "--font-fraunces", subsets: ["latin"], axes: ["SOFT", "opsz"] });

export const metadata: Metadata = {
  title: "FlowMind · Slides in, study notes out",
  description: "Upload your lecture slides, get clear study notes, test yourself and track your progress.",
};

// Every page is wrapped in Shell: logo, the four tabs, theme switch and toasts.
export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      data-theme={DEFAULT_THEME}
      suppressHydrationWarning // the theme script below may change data-theme before React starts
      className={`${geistSans.variable} ${geistMono.variable} ${fraunces.variable} h-full antialiased`}
    >
      <head>
        {/* Apply the saved theme before the first paint (no flash of the wrong colours). */}
        <script dangerouslySetInnerHTML={{ __html: THEME_INIT_SCRIPT }} />
      </head>
      <body className="min-h-full font-sans text-ink-soft">
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
