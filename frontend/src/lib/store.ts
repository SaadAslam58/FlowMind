"use client";

/**
 * Small shared state for the whole app, without a library.
 *
 *   - which note is open in the Notes tab, and which note the Test tab is testing
 *     (so "Read notes" / "Take the test" buttons on other tabs can open them)
 *   - the toast messages at the bottom of the screen (with an optional Undo button)
 *
 * Each store keeps its value in a variable and tells subscribed components when it
 * changes; useSyncExternalStore re-renders them.
 */

import { useSyncExternalStore } from "react";

function createStore<T>(initial: T) {
  let value = initial;
  const listeners = new Set<() => void>();
  return {
    get: () => value,
    set(next: T | ((current: T) => T)) {
      value = typeof next === "function" ? (next as (current: T) => T)(value) : next;
      listeners.forEach((listener) => listener());
    },
    subscribe(listener: () => void) {
      listeners.add(listener);
      return () => listeners.delete(listener);
    },
  };
}

// ---------------------------------------------------------------------------
// Open note (Notes tab) and test note (Test tab)
// ---------------------------------------------------------------------------

type Selection = { readId: number | null; testId: number | null };
const selection = createStore<Selection>({ readId: null, testId: null });

export function useSelection(): Selection {
  return useSyncExternalStore(selection.subscribe, selection.get, selection.get);
}

export function openNote(id: number | null) {
  selection.set((s) => ({ ...s, readId: id }));
}

export function testNote(id: number | null) {
  selection.set((s) => ({ ...s, testId: id }));
}

// ---------------------------------------------------------------------------
// "Notes changed" counter: lists reload when a note is deleted or restored.
// ---------------------------------------------------------------------------

const notesVersion = createStore(0);

export function useNotesVersion(): number {
  return useSyncExternalStore(notesVersion.subscribe, notesVersion.get, notesVersion.get);
}

export function notesChanged() {
  notesVersion.set((v) => v + 1);
}

// ---------------------------------------------------------------------------
// Toasts
// ---------------------------------------------------------------------------

export type Toast = {
  id: number;
  text: string;
  tone: "ok" | "error";
  action?: { label: string; run: () => void };
};

const toasts = createStore<Toast[]>([]);
let nextToastId = 1;
const EMPTY: Toast[] = [];

export function useToasts(): Toast[] {
  return useSyncExternalStore(toasts.subscribe, toasts.get, () => EMPTY);
}

export function dismissToast(id: number) {
  toasts.set((list) => list.filter((t) => t.id !== id));
}

export function toast(text: string, options: { tone?: Toast["tone"]; action?: Toast["action"] } = {}) {
  const id = nextToastId++;
  toasts.set((list) => [...list.slice(-2), { id, text, tone: options.tone ?? "ok", action: options.action }]);
  window.setTimeout(() => dismissToast(id), options.action ? 7000 : 3500);
}
