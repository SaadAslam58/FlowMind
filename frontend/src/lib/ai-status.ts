"use client";

import { useSyncExternalStore } from "react";
import { api } from "./api";

/**
 * Is the AI set up on the backend? Asked once, shared by every tab.
 *   "loading" | "on" | "off" (no OpenAI key) | "offline" (backend not reachable)
 */
export type AiStatus = "loading" | "on" | "off" | "offline";

let status: AiStatus = "loading";
let asked = false;
const listeners = new Set<() => void>();

function ask() {
  asked = true;
  api
    .status()
    .then((s) => (status = s.ai_enabled ? "on" : "off"))
    .catch(() => (status = "offline"))
    .finally(() => listeners.forEach((listener) => listener()));
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  if (!asked) ask();
  return () => listeners.delete(listener);
}

/** Ask the backend again (e.g. after it was offline). */
export function refreshAiStatus() {
  ask();
}

export function useAiStatus(): AiStatus {
  return useSyncExternalStore(subscribe, () => status, () => "loading");
}
