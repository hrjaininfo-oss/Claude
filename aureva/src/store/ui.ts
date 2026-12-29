import { create } from "zustand";

export type Panel = "menu" | "search" | "bag" | "size-guide";

interface UIState {
  panel: Panel | null;
  /** Department shown when the size guide opens */
  guide: "women" | "men";
  toast: { id: number; message: string } | null;
  open: (panel: Panel) => void;
  openGuide: (guide: "women" | "men") => void;
  close: () => void;
  notify: (message: string) => void;
  clearToast: () => void;
}

export const useUI = create<UIState>((set) => ({
  panel: null,
  guide: "women",
  toast: null,
  open: (panel) => set({ panel }),
  openGuide: (guide) => set({ panel: "size-guide", guide }),
  close: () => set({ panel: null }),
  notify: (message) => set({ toast: { id: Date.now(), message } }),
  clearToast: () => set({ toast: null }),
}));
