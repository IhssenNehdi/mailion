import { useEffect, useState } from "react";
import {
  getAutoPollStatus,
  getEmails,
  getInterviews,
  getRejections,
  getStatusUpdates,
  manualPoll,
  startAutoPoll,
  stopAutoPoll,
  type PollRequest,
} from "./api/mailoApi";

import AgentChatBubble from "./components/agentchatbubble";

type MailCategory = "interviews" | "rejections" | "statusUpdates" | "emails";

const categories: {
  id: MailCategory;
  title: string;
  accent: string;
  description: string;
}[] = [
  {
    id: "interviews",
    title: "Interviews",
    accent: "border-emerald-400 bg-emerald-400/10 text-emerald-100",
    description: "Replies that look like calls, screens, or next steps.",
  },
  {
    id: "rejections",
    title: "Rejections",
    accent: "border-rose-400 bg-rose-400/10 text-rose-100",
    description: "No-thanks messages and closed applications.",
  },
  {
    id: "statusUpdates",
    title: "Status Updates",
    accent: "border-amber-300 bg-amber-300/10 text-amber-100",
    description: "General progress updates from companies and recruiters.",
  },
  {
    id: "emails",
    title: "All Emails",
    accent: "border-sky-400 bg-sky-400/10 text-sky-100",
    description: "Everything Mailo has pulled from the mailbox.",
  },
];

export default function App() {
  const [maxResults, setMaxResults] = useState(5);
  const [newerThanDays, setNewerThanDays] = useState(7);
  const [intervalSeconds, setIntervalSeconds] = useState(300);
  const [activeCategory, setActiveCategory] =
    useState<MailCategory>("interviews");

  const [loading, setLoading] = useState(false);
  const [pollResult, setPollResult] = useState<any>(null);
  const [autoStatus, setAutoStatus] = useState<any>(null);

  const [emails, setEmails] = useState<any[]>([]);
  const [interviews, setInterviews] = useState<any[]>([]);
  const [rejections, setRejections] = useState<any[]>([]);
  const [statusUpdates, setStatusUpdates] = useState<any[]>([]);

  const categoryData: Record<MailCategory, any[]> = {
    interviews,
    rejections,
    statusUpdates,
    emails,
  };

  const activeCategoryMeta =
    categories.find((category) => category.id === activeCategory) ??
    categories[0];

  const pollPayload: PollRequest = {
    max_results: maxResults,
    unread: false,
    newer_than_days: newerThanDays,
  };

  async function refreshData() {
    const [e, i, r, s, auto] = await Promise.all([
      getEmails(),
      getInterviews(),
      getRejections(),
      getStatusUpdates(),
      getAutoPollStatus(),
    ]);

    setEmails(e);
    setInterviews(i);
    setRejections(r);
    setStatusUpdates(s);
    setAutoStatus(auto);
  }

  async function handleManualPoll() {
    setLoading(true);
    try {
      const result = await manualPoll(pollPayload);
      setPollResult(result);
      await refreshData();
    } finally {
      setLoading(false);
    }
  }

  async function handleToggleAutoPoll() {
    setLoading(true);
    try {
      if (autoStatus?.running) {
        await stopAutoPoll();
      } else {
        await startAutoPoll(intervalSeconds, pollPayload);
      }
      await refreshData();
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    refreshData();

    const timer = setInterval(() => {
      refreshData();
    }, 5000);

    return () => clearInterval(timer);
  }, []);

  return (
    <main className="min-h-screen bg-[#101316] text-zinc-100">
      <header className="border-b border-white/10 bg-[#15191d] px-5 py-5 sm:px-8">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <h1 className="text-3xl font-bold tracking-tight">Mailo</h1>
            <p className="mt-1 text-sm text-zinc-400">
              Job inbox, sorted into the stuff you actually care about.
            </p>
          </div>

          <div className="flex items-center gap-3 rounded-lg border border-white/10 bg-black/20 px-3 py-2">
            <span
              className={`h-2.5 w-2.5 rounded-full ${
                autoStatus?.running ? "bg-emerald-400" : "bg-zinc-500"
              }`}
            />
            <span className="text-sm text-zinc-300">
              Auto poll {autoStatus?.running ? "running" : "stopped"}
            </span>
          </div>
        </div>
      </header>

      <section className="mx-auto grid max-w-7xl gap-5 p-5 sm:p-8">
        <div className="rounded-lg border border-white/10 bg-[#181d21] p-5 shadow-2xl shadow-black/20">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
            <div>
              <h2 className="text-lg font-semibold">Polling Control</h2>
              <p className="mt-1 text-sm text-zinc-400">
                Pull fresh unread mail now, or let Mailo keep checking.
              </p>
            </div>

            <div className="flex flex-wrap items-end gap-3">
              <NumberField
                label="Max"
                value={maxResults}
                onChange={setMaxResults}
              />
              <NumberField
                label="Days"
                value={newerThanDays}
                onChange={setNewerThanDays}
              />
              <NumberField
                label="Interval"
                value={intervalSeconds}
                onChange={setIntervalSeconds}
              />

              <button
                onClick={handleManualPoll}
                disabled={loading}
                className="h-11 rounded-md bg-sky-500 px-4 text-sm font-semibold text-white transition hover:bg-sky-400 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {loading ? "Working..." : "Poll Now"}
              </button>

              <button
                onClick={handleToggleAutoPoll}
                disabled={loading}
                aria-pressed={Boolean(autoStatus?.running)}
                className={`flex h-11 min-w-36 items-center justify-between gap-3 rounded-full border px-2 pl-4 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-50 ${
                  autoStatus?.running
                    ? "border-emerald-400/50 bg-emerald-400/15 text-emerald-100"
                    : "border-white/10 bg-zinc-950/70 text-zinc-300"
                }`}
              >
                <span>Auto poll</span>
                <span
                  className={`flex h-7 w-12 items-center rounded-full p-1 transition ${
                    autoStatus?.running ? "bg-emerald-400" : "bg-zinc-700"
                  }`}
                >
                  <span
                    className={`h-5 w-5 rounded-full bg-white transition ${
                      autoStatus?.running ? "translate-x-5" : ""
                    }`}
                  />
                </span>
              </button>
            </div>
          </div>

          {pollResult && (
            <pre className="mt-4 max-h-44 overflow-auto rounded-md border border-white/10 bg-black/30 p-4 text-xs text-zinc-300">
              {JSON.stringify(pollResult, null, 2)}
            </pre>
          )}
        </div>

        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {categories.map((category) => (
            <button
              key={category.id}
              onClick={() => setActiveCategory(category.id)}
              className={`rounded-lg border p-4 text-left transition hover:-translate-y-0.5 hover:border-white/25 ${
                activeCategory === category.id
                  ? category.accent
                  : "border-white/10 bg-[#181d21] text-zinc-300"
              }`}
            >
              <span className="block text-sm font-medium">
                {category.title}
              </span>
              <span className="mt-2 block text-3xl font-bold">
                {categoryData[category.id].length}
              </span>
            </button>
          ))}
        </div>

        <DataWindow
          title={activeCategoryMeta.title}
          description={activeCategoryMeta.description}
          data={categoryData[activeCategory]}
        />
      </section>
      <AgentChatBubble />
    </main>
  );
}

function NumberField({
  label,
  value,
  onChange,
}: {
  label: string;
  value: number;
  onChange: (value: number) => void;
}) {
  return (
    <label className="grid gap-1">
      <span className="text-xs font-medium uppercase text-zinc-500">
        {label}
      </span>
      <input
        className="h-11 w-24 rounded-md border border-white/10 bg-zinc-950/70 px-3 text-sm text-zinc-100 outline-none transition focus:border-sky-400"
        type="number"
        min={1}
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
      />
    </label>
  );
}

function DataWindow({
  title,
  description,
  data,
}: {
  title: string;
  description: string;
  data: any[];
}) {
  return (
    <section className="min-h-[28rem] rounded-lg border border-white/10 bg-[#181d21] shadow-2xl shadow-black/20">
      <div className="flex flex-col gap-1 border-b border-white/10 px-5 py-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h2 className="text-xl font-semibold">{title}</h2>
          <p className="mt-1 text-sm text-zinc-400">{description}</p>
        </div>
        <p className="text-sm text-zinc-500">{data.length} records</p>
      </div>

      <div className="grid max-h-[34rem] min-w-0 gap-3 overflow-auto overflow-x-hidden p-4">
        {data.length === 0 && (
          <div className="grid min-h-72 place-items-center rounded-md border border-dashed border-white/10 bg-black/20 text-zinc-500">
            No records yet.
          </div>
        )}

        {data.map((item, index) => (
          <div
            key={index}
            className="min-w-0 rounded-md border border-white/10 bg-[#101316] p-4 transition hover:border-white/20"
          >
            <div className="flex min-w-0 flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
              <div className="min-w-0">
                <p className="truncate font-semibold text-zinc-100">
                  {item.company || item.subject || "Unknown"}
                </p>
                <p className="mt-1 overflow-hidden text-ellipsis break-words text-sm text-zinc-400">
                  {item.role || item.sender || item.status || item.reason || ""}
                </p>
              </div>

              {(item.received_at || item.processed_at) && (
                <p className="max-w-full shrink-0 break-words text-xs text-zinc-500 sm:max-w-56 sm:text-right">
                  {item.received_at || item.processed_at}
                </p>
              )}
            </div>

            {item.body_preview && (
              <p className="mt-3 line-clamp-4 min-w-0 break-words text-sm leading-6 text-zinc-300">
                {item.body_preview}
              </p>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}
