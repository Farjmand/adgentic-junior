import Markdown from "react-markdown";

interface ChatResponseProps {
  report: string;
}

export default function ChatResponse({ report }: ChatResponseProps) {
  return (
    <article className="prose prose-gray max-w-none rounded-lg border border-gray-200 bg-white p-6">
      <Markdown>{report}</Markdown>
    </article>
  );
}
