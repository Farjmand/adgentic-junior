import { useState } from "react";

interface ChatInputProps {
  loading: boolean;
  onSubmit: (prompt: string) => void;
}

export default function ChatInput({ loading, onSubmit }: ChatInputProps) {
  const [prompt, setPrompt] = useState("");

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const trimmed = prompt.trim();
    if (!trimmed || loading) return;
    onSubmit(trimmed);
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-3">
      <textarea
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
        disabled={loading}
        placeholder="Describe the campaign you want to generate…"
        rows={4}
        className="w-full resize-none rounded-lg border border-gray-300 p-3 text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:cursor-not-allowed disabled:bg-gray-50 disabled:text-gray-400"
      />
      <button
        type="submit"
        disabled={loading || !prompt.trim()}
        className="self-end rounded-lg bg-blue-600 px-6 py-2 text-white font-medium hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50 transition-colors"
      >
        {loading ? "Generating…" : "Generate"}
      </button>
    </form>
  );
}
