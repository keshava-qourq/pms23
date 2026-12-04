// Hand-written: the generated design mockup rendered sample data only and
// never called the backend. This wires the reminders panel to the real
// GET /notifications and PATCH /notifications/{id}/read endpoints per
// AC-034, and the personal goals panel to GET /dashboard/me per AC-035,
// AC-036 and AC-037.
import * as React from "react";

import { apiFetch } from "@/lib/api";
import { useNavigate } from "@/lib/navigate";

interface Notification {
  id: string;
  user_id: string;
  type: string;
  message: string;
  is_read: boolean;
  email_status?: string | null;
  created_at: string;
}

interface DashboardGoal {
  id: string;
  title: string;
  progress_type: string;
  progress_percent: number | null;
  status: string;
  due_date: string;
  is_overdue: boolean;
  is_due_soon: boolean;
}

interface PersonalDashboard {
  goals: DashboardGoal[];
  has_goals: boolean;
}

type Phase = "loading" | "ready" | "error";

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function formatDueDate(iso: string): string {
  const [y, m, d] = iso.split("-").map(Number);
  return `Due ${d} ${MONTHS[m - 1]} ${y}`;
}

export default function Screen() {
  const navigate = useNavigate();
  const [phase, setPhase] = React.useState<Phase>("loading");
  const [notifications, setNotifications] = React.useState<Notification[]>([]);
  const [dismissError, setDismissError] = React.useState<string | null>(null);
  const [dismissingId, setDismissingId] = React.useState<string | null>(null);

  const [goalsPhase, setGoalsPhase] = React.useState<Phase>("loading");
  const [dashboard, setDashboard] = React.useState<PersonalDashboard>({
    goals: [],
    has_goals: false,
  });

  const load = React.useCallback(() => {
    setPhase("loading");
    apiFetch<Notification[]>("/notifications")
      .then((data) => {
        setNotifications(data);
        setPhase("ready");
      })
      .catch(() => {
        setPhase("error");
      });
  }, []);

  const loadDashboard = React.useCallback(() => {
    setGoalsPhase("loading");
    apiFetch<PersonalDashboard>("/dashboard/me")
      .then((data) => {
        setDashboard(data);
        setGoalsPhase("ready");
      })
      .catch(() => {
        setGoalsPhase("error");
      });
  }, []);

  React.useEffect(() => {
    load();
  }, [load]);

  React.useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const dismiss = async (id: string) => {
    setDismissError(null);
    setDismissingId(id);
    try {
      await apiFetch(`/notifications/${id}/read`, { method: "PATCH" });
      setNotifications((prev) => prev.filter((n) => n.id !== id));
    } catch {
      setDismissError("Couldn't dismiss that reminder. Try again.");
    } finally {
      setDismissingId(null);
    }
  };

  return (
    <div className="px-6 py-8">
      <h1 className="text-2xl font-semibold">My goals</h1>

      <section aria-label="Goals" className="mt-6">
        {goalsPhase === "loading" ? (
          <p className="text-sm text-neutral-400">Loading your goals…</p>
        ) : goalsPhase === "error" ? (
          <div>
            <p role="alert" className="text-sm text-red-400">
              Couldn't load your goals. Try again.
            </p>
            <button
              type="button"
              onClick={loadDashboard}
              className="mt-2 rounded border border-neutral-600 px-3 py-1.5 text-sm"
            >
              Retry
            </button>
          </div>
        ) : !dashboard.has_goals || dashboard.goals.length === 0 ? (
          <div>
            <h2 className="text-lg font-medium">No goals yet</h2>
            <p className="mt-1 text-sm text-neutral-400">
              Create your first goal to start tracking your progress.
            </p>
            <button
              type="button"
              onClick={() => navigate("goal-detail")}
              className="mt-3 rounded border border-neutral-600 px-3 py-1.5 text-sm"
            >
              Create a goal
            </button>
          </div>
        ) : (
          <ul className="space-y-3">
            {dashboard.goals.map((g) => {
              const flagged = g.is_overdue || g.is_due_soon;
              return (
                <li
                  key={g.id}
                  className={`border-b border-neutral-700 pb-3 ${
                    flagged ? "border-l-4 border-l-amber-500 pl-3" : ""
                  }`}
                >
                  <div className="flex items-center justify-between gap-4">
                    <span className="font-medium">{g.title}</span>
                    {g.is_overdue ? (
                      <span className="text-xs font-semibold text-red-400">Overdue</span>
                    ) : g.is_due_soon ? (
                      <span className="text-xs font-semibold text-amber-400">Due soon</span>
                    ) : null}
                  </div>
                  <p className="mt-1 text-sm text-neutral-400">
                    {g.progress_type === "percent" ? `${g.progress_percent ?? 0}%` : g.status}
                  </p>
                  <p className="text-sm text-neutral-400">{formatDueDate(g.due_date)}</p>
                </li>
              );
            })}
          </ul>
        )}
      </section>

      <section aria-label="Reminders" className="mt-8">
        <h2 className="text-lg font-medium">Reminders</h2>

        {dismissError ? (
          <p role="alert" className="mt-3 text-sm text-red-400">
            {dismissError}
          </p>
        ) : null}

        {phase === "loading" ? (
          <p className="mt-3 text-sm text-neutral-400">Loading your reminders…</p>
        ) : phase === "error" ? (
          <div className="mt-3">
            <p className="text-sm text-red-400">Couldn't load your reminders. Try again.</p>
            <button
              type="button"
              onClick={load}
              className="mt-2 rounded border border-neutral-600 px-3 py-1.5 text-sm"
            >
              Retry
            </button>
          </div>
        ) : notifications.length === 0 ? (
          <div className="mt-3">
            <p className="text-sm font-medium">No reminders right now</p>
            <p className="mt-1 text-sm text-neutral-400">
              When a due date comes close or a check-in slips past its cadence, the reminder appears
              here.
            </p>
          </div>
        ) : (
          <ul className="mt-3 space-y-3">
            {notifications.map((n) => (
              <li
                key={n.id}
                className="flex items-start justify-between gap-4 border-b border-neutral-700 pb-3"
              >
                <div>
                  <p className="text-sm">{n.message}</p>
                  {!n.is_read ? (
                    <span className="mt-1 inline-block text-xs text-emerald-400">Unread</span>
                  ) : null}
                </div>
                <button
                  type="button"
                  aria-label={`Dismiss reminder ${n.id}`}
                  disabled={dismissingId === n.id}
                  onClick={() => dismiss(n.id)}
                  className="rounded border border-neutral-600 px-3 py-1.5 text-sm disabled:opacity-60"
                >
                  {`Dismiss reminder ${n.id}`}
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
