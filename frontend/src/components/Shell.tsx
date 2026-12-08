"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { BookOpen, ClipboardCheck, Moon, Sparkles, Sun, TrendingUp, X } from "lucide-react";
import { dismissToast, useToasts } from "@/lib/store";
import { setTheme, useTheme } from "@/lib/theme";

// The four tabs, in the order you use them: make notes -> read them -> test yourself -> see progress.
const TABS = [
  { href: "/", label: "Create", icon: Sparkles },
  { href: "/notes", label: "Notes", icon: BookOpen },
  { href: "/test", label: "Test", icon: ClipboardCheck },
  { href: "/progress", label: "Progress", icon: TrendingUp },
] as const;

function isActive(pathname: string, href: string) {
  return href === "/" ? pathname === "/" : pathname.startsWith(href);
}

export function Shell({ children }: { children: ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="min-h-dvh">
      <header className="sticky top-0 z-30 border-b border-line/70 bg-desk/85 backdrop-blur-md">
        <div className="mx-auto flex h-16 max-w-5xl items-center gap-3 px-4 sm:px-6">
          <Logo />

          {/* Tabs (tablet and desktop). Phones get the bar at the bottom. */}
          <nav aria-label="Main" className="mx-auto hidden rounded-full border border-line bg-paper p-1 shadow-card md:flex">
            {TABS.map((tab, index) => {
              const active = isActive(pathname, tab.href);
              return (
                <Link
                  key={tab.href}
                  href={tab.href}
                  aria-current={active ? "page" : undefined}
                  className={`flex items-center gap-2 rounded-full px-4 py-2 text-sm font-semibold transition ${
                    active ? "bg-inverse text-on-inverse" : "text-muted hover:text-ink"
                  }`}
                >
                  <span
                    className={`grid size-5 place-items-center rounded-full font-mono text-[11px] ${
                      active ? "bg-accent text-on-accent" : "bg-raised text-muted"
                    }`}
                  >
                    {index + 1}
                  </span>
                  {tab.label}
                </Link>
              );
            })}
          </nav>

          <ThemeToggle />
        </div>
      </header>

      <main className="mx-auto w-full max-w-5xl px-4 pt-8 pb-32 sm:px-6 sm:pt-12 md:pb-20">{children}</main>

      {/* Phone tab bar */}
      <nav
        aria-label="Main"
        className="fixed inset-x-3 bottom-3 z-30 grid grid-cols-4 rounded-3xl border border-line bg-paper/95 p-1.5 shadow-card backdrop-blur md:hidden"
      >
        {TABS.map((tab) => {
          const active = isActive(pathname, tab.href);
          const Icon = tab.icon;
          return (
            <Link
              key={tab.href}
              href={tab.href}
              aria-current={active ? "page" : undefined}
              className={`flex flex-col items-center gap-0.5 rounded-2xl py-2 text-[11px] font-semibold transition ${
                active ? "bg-inverse text-on-inverse" : "text-muted"
              }`}
            >
              <Icon className="size-5" aria-hidden />
              {tab.label}
            </Link>
          );
        })}
      </nav>

      <Toaster />
    </div>
  );
}

function Logo() {
  return (
    <Link href="/" className="flex shrink-0 items-center gap-2" aria-label="FlowMind home">
      <span className="grid size-9 rotate-[-6deg] place-items-center rounded-xl bg-accent font-serif text-lg font-bold text-on-accent shadow-card">
        F
      </span>
      <span className="font-serif text-xl font-semibold tracking-tight text-ink">
        FlowMind<span className="text-accent">.</span>
      </span>
    </Link>
  );
}

function ThemeToggle() {
  const theme = useTheme();
  const next = theme === "paper" ? "night" : "paper";
  const Icon = theme === "paper" ? Moon : Sun;
  return (
    <button
      type="button"
      onClick={() => setTheme(next)}
      className="ml-auto grid size-10 shrink-0 place-items-center rounded-full border border-line bg-paper text-ink transition hover:bg-raised md:ml-0"
      aria-label={`Switch to ${next} theme`}
      title={`Switch to ${next} theme`}
    >
      <Icon className="size-4" aria-hidden />
    </button>
  );
}

function Toaster() {
  const toasts = useToasts();
  return (
    <div className="pointer-events-none fixed inset-x-0 bottom-24 z-40 flex flex-col items-center gap-2 px-4 md:bottom-6" aria-live="polite">
      {toasts.map((t) => (
        <div
          key={t.id}
          className={`rise pointer-events-auto flex max-w-md items-center gap-3 rounded-full py-2 pr-2 pl-5 text-sm font-medium shadow-card ${
            t.tone === "error" ? "bg-coral text-coral-ink" : "bg-inverse text-on-inverse"
          }`}
        >
          <span className="wrap-anywhere min-w-0">{t.text}</span>
          {t.action && (
            <button
              type="button"
              onClick={() => {
                t.action?.run();
                dismissToast(t.id);
              }}
              className="shrink-0 rounded-full bg-accent px-3 py-1 text-xs font-bold text-on-accent"
            >
              {t.action.label}
            </button>
          )}
          <button type="button" onClick={() => dismissToast(t.id)} className="grid size-7 shrink-0 place-items-center rounded-full opacity-70 hover:opacity-100" aria-label="Dismiss">
            <X className="size-3.5" aria-hidden />
          </button>
        </div>
      ))}
    </div>
  );
}
