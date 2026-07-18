import { useState } from "react";
import { sendAgentMessage } from "../api/mailoApi";

type Message = {
  role: "user" | "agent";
  text: string;
};

export default function AgentChatBubble() {
  const [open, setOpen] = useState(false);
  const [input, setInput] = useState("");
  const [threadId, setThreadId] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const [messages, setMessages] = useState<Message[]>([
    {
      role: "agent",
      text: "Hey, I'm Mailo. Ask me about your emails, interviews, rejections, or status updates.",
    },
  ]);

  async function handleSend() {
    const trimmed = input.trim();
    if (!trimmed || sending) return;

    setInput("");
    setSending(true);
    setMessages((prev) => [...prev, { role: "user", text: trimmed }]);

    try {
      const response = await sendAgentMessage({
        message: trimmed,
        thread_id: threadId,
      });

      setThreadId(response.thread_id);
      setMessages((prev) => [
        ...prev,
        { role: "agent", text: response.answer },
      ]);
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        {
          role: "agent",
          text:
            error instanceof Error
              ? `I hit an error: ${error.message}`
              : "I hit an error while talking to the agent.",
        },
      ]);
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="fixed bottom-6 right-6 z-50">
      {open && (
        <div className="mb-4 flex h-[520px] w-[380px] max-w-[calc(100vw-3rem)] flex-col overflow-hidden rounded-2xl border border-slate-700 bg-slate-900 shadow-2xl">
          <div className="border-b border-slate-800 bg-slate-950 px-5 py-4">
            <p className="font-semibold text-white">Mailo Agent</p>
            <p className="text-sm text-slate-400">Personal mail assistant</p>
          </div>

          <div className="flex-1 space-y-3 overflow-y-auto p-4">
            {messages.map((message, index) => (
              <div
                key={index}
                className={`flex ${
                  message.role === "user" ? "justify-end" : "justify-start"
                }`}
              >
                <div
                  className={`max-w-[80%] whitespace-pre-wrap break-words rounded-2xl px-4 py-2 text-sm ${
                    message.role === "user"
                      ? "bg-blue-600 text-white"
                      : "bg-slate-800 text-slate-200"
                  }`}
                >
                  {message.text}
                </div>
              </div>
            ))}

            {sending && (
              <div className="flex justify-start">
                <div className="rounded-2xl bg-slate-800 px-4 py-2 text-sm text-slate-400">
                  Thinking...
                </div>
              </div>
            )}
          </div>

          <div className="border-t border-slate-800 p-3">
            <div className="flex gap-2">
              <input
                className="min-w-0 flex-1 rounded-xl bg-slate-800 px-4 py-2 text-sm text-white outline-none placeholder:text-slate-500 disabled:cursor-not-allowed disabled:opacity-60"
                placeholder="Ask Mailo..."
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter") handleSend();
                }}
                disabled={sending}
              />

              <button
                onClick={handleSend}
                disabled={sending}
                className="rounded-xl bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-500 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {sending ? "..." : "Send"}
              </button>
            </div>
          </div>
        </div>
      )}

      <button
        onClick={() => setOpen((prev) => !prev)}
        className="flex h-16 w-16 items-center justify-center rounded-full bg-blue-600 text-sm font-bold text-white shadow-2xl transition hover:scale-105 hover:bg-blue-500"
        title="Open Mailo Agent"
      >
        AI
      </button>
    </div>
  );
}
