const API_BASE = "http://127.0.0.1:8000";

export type PollRequest = {
  max_results: number;
  query?: string;
  unread: boolean;
  newer_than_days?: number | null;
  older_than_days?: number | null;
  after?: string | null;
  before?: string | null;
  from_sender?: string | null;
  label?: string | null;
};

export type AgentChatRequest = {
  message: string;
  thread_id?: string | null;
};

export type AgentChatResponse = {
  thread_id: string;
  answer: string;
  action?: string | null;
  retrieved_email_count: number;
};

export async function manualPoll(payload: PollRequest) {
  const res = await fetch(`${API_BASE}/api/poll/`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) throw new Error("Manual poll failed");
  return res.json();
}

export async function startAutoPoll(interval_seconds: number, poll_params: PollRequest) {
  const res = await fetch(`${API_BASE}/api/auto_poll/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ interval_seconds, poll_params }),
  });

  if (!res.ok) throw new Error("Start auto poll failed");
  return res.json();
}

export async function stopAutoPoll() {
  const res = await fetch(`${API_BASE}/api/auto_poll/stop`, {
    method: "POST",
  });

  if (!res.ok) throw new Error("Stop auto poll failed");
  return res.json();
}

export async function getAutoPollStatus() {
  const res = await fetch(`${API_BASE}/api/auto_poll/status`);
  if (!res.ok) throw new Error("Get auto poll status failed");
  return res.json();
}

export async function getEmails() {
  const res = await fetch(`${API_BASE}/api/data/emails`);
  if (!res.ok) throw new Error("Get emails failed");
  return res.json();
}

export async function getInterviews() {
  const res = await fetch(`${API_BASE}/api/data/interviews`);
  if (!res.ok) throw new Error("Get interviews failed");
  return res.json();
}

export async function getRejections() {
  const res = await fetch(`${API_BASE}/api/data/rejections`);
  if (!res.ok) throw new Error("Get rejections failed");
  return res.json();
}

export async function getStatusUpdates() {
  const res = await fetch(`${API_BASE}/api/data/status-updates`);
  if (!res.ok) throw new Error("Get status updates failed");
  return res.json();
}

export async function sendAgentMessage(payload: AgentChatRequest): Promise<AgentChatResponse> {
  const res = await fetch(`${API_BASE}/api/agent/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

  if (!res.ok) {
    const error = await res.json().catch(() => null);
    throw new Error(error?.detail || "Agent chat failed");
  }

  return res.json();
}
