import { useState } from "react";
import { generateCampaign } from "./api/campaigns";
import ChatInput from "./components/ChatInput";
import ChatResponse from "./components/ChatResponse";
import Spinner from "./components/Spinner";

type AppState =
  | { phase: "idle" }
  | { phase: "loading" }
  | { phase: "success"; report: string }
  | { phase: "error"; message: string };

export default function App() {
  const [state, setState] = useState<AppState>({ phase: "idle" });

  async function handleSubmit(prompt: string) {
    setState({ phase: "loading" });
    try {
      const report = await generateCampaign(prompt);
      setState({ phase: "success", report });
    } catch (err) {
      const message = err instanceof Error ? err.message : "An unexpected error occurred.";
      setState({ phase: "error", message });
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 px-4 py-12">
      <div className="mx-auto max-w-3xl space-y-8">
        <header>
          <h1 className="text-3xl font-bold text-gray-900">Adgentic</h1>
          <p className="mt-1 text-gray-500">AI-powered advertising campaign brief generator</p>
        </header>

        <ChatInput loading={state.phase === "loading"} onSubmit={handleSubmit} />

        {state.phase === "loading" && (
          <div className="flex items-center gap-3 text-gray-500">
            <Spinner />
            <span>Generating your campaign brief…</span>
          </div>
        )}

        {state.phase === "error" && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-red-700">
            {state.message}
          </div>
        )}

        {state.phase === "success" && <ChatResponse report={state.report} />}
      </div>
    </div>
  );
}
