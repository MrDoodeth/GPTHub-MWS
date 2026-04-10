import { create } from 'zustand'

interface ImageState {
  pendingImageUrls: string[]
  addImage: (url: string) => void
  clearImages: () => void
}

export const useImageStore = create<ImageState>((set) => ({
  pendingImageUrls: [],
  addImage: (url) => set((s) => ({ pendingImageUrls: [...s.pendingImageUrls, url] })),
  clearImages: () => set({ pendingImageUrls: [] }),
}))
