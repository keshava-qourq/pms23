import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, describe, expect, it, vi } from "vitest";

import Dashboard from "./Dashboard";

function jsonResponse(body: unknown, status = 200) {
  return new Response(JSON.stringify(body), { status });
}

function notification(overrides: Record<string, unknown> = {}) {
  return {
    id: "notif-1",
    user_id: "u-self",
    type: "due_soon",
    message: "“Cut onboarding drop-off from 34% to 20%” is due in 9 days.",
    is_read: false,
    email_status: "sent",
    created_at: "2026-11-05T08:40:00",
    ...overrides,
  };
}

function renderDashboard() {
  return render(
    <MemoryRouter initialEntries={["/dashboard"]}>
      <Dashboard />
    </MemoryRouter>,
  );
}

function dashboardGoal(overrides: Record<string, unknown> = {}) {
  return {
    id: "goal-1",
    title: "Cut onboarding drop-off from 34% to 20%",
    progress_type: "percent",
    progress_percent: 55,
    status: "In progress",
    due_date: "2026-12-19",
    is_overdue: false,
    is_due_soon: false,
    ...overrides,
  };
}

function routeFetch(notifications: unknown[], dashboard: unknown) {
  return vi.fn((url: string) => {
    if (url.includes("/dashboard/me")) return Promise.resolve(jsonResponse(dashboard));
    if (url.includes("/notifications")) return Promise.resolve(jsonResponse(notifications));
    return Promise.resolve(jsonResponse({}));
  });
}

describe("Dashboard personal goals panel", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("[AC-035] shows a loading state while GET /dashboard/me is in flight", async () => {
    let resolveFetch: (value: Response) => void = () => {};
    const pending = new Promise<Response>((resolve) => {
      resolveFetch = resolve;
    });
    vi.stubGlobal(
      "fetch",
      vi.fn((url: string) => {
        if (url.includes("/dashboard/me")) return pending;
        return Promise.resolve(jsonResponse([]));
      }),
    );

    renderDashboard();

    expect(screen.getAllByText(/loading your goals/i).length).toBeGreaterThan(0);

    resolveFetch(jsonResponse({ goals: [], has_goals: false }));
    await screen.findByText("No goals yet");
  });

  it("[AC-035] shows goals with their progress and due date on success", async () => {
    const goal = dashboardGoal();
    vi.stubGlobal("fetch", routeFetch([], { goals: [goal], has_goals: true }));

    renderDashboard();

    expect(await screen.findByText(goal.title)).toBeInTheDocument();
    expect(screen.getByText("55%")).toBeInTheDocument();
    expect(screen.getByText("Due 19 Dec 2026")).toBeInTheDocument();
  });

  it("[AC-036] flags an overdue goal", async () => {
    const goal = dashboardGoal({ is_overdue: true });
    vi.stubGlobal("fetch", routeFetch([], { goals: [goal], has_goals: true }));

    renderDashboard();

    await screen.findByText(goal.title);
    expect(screen.getByText("Overdue")).toBeInTheDocument();
  });

  it("[AC-036] flags a goal that is due soon", async () => {
    const goal = dashboardGoal({ is_due_soon: true });
    vi.stubGlobal("fetch", routeFetch([], { goals: [goal], has_goals: true }));

    renderDashboard();

    await screen.findByText(goal.title);
    expect(screen.getByText("Due soon")).toBeInTheDocument();
  });

  it("[AC-037] shows an empty state inviting me to create a goal when I have none", async () => {
    vi.stubGlobal("fetch", routeFetch([], { goals: [], has_goals: false }));

    renderDashboard();

    expect(await screen.findByText("No goals yet")).toBeInTheDocument();
    expect(
      screen.getByText("Create your first goal to start tracking your progress."),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Create a goal" })).toBeInTheDocument();
  });

  it("[AC-035] shows an error state when GET /dashboard/me fails and retries on request", async () => {
    const goal = dashboardGoal();
    let calls = 0;
    vi.stubGlobal(
      "fetch",
      vi.fn((url: string) => {
        if (url.includes("/dashboard/me")) {
          calls += 1;
          if (calls === 1) return Promise.resolve(new Response(null, { status: 500 }));
          return Promise.resolve(jsonResponse({ goals: [goal], has_goals: true }));
        }
        return Promise.resolve(jsonResponse([]));
      }),
    );

    renderDashboard();

    const alert = await screen.findByRole("alert", undefined, { timeout: 3000 });
    expect(alert).toHaveTextContent(/couldn.t load your goals/i);

    const user = userEvent.setup();
    await user.click(screen.getByRole("button", { name: /retry/i, hidden: true }));

    expect(await screen.findByText(goal.title)).toBeInTheDocument();
  });
});

describe("Dashboard reminders panel", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("[AC-034] shows a loading state while GET /notifications is in flight", async () => {
    let resolveFetch: (value: Response) => void = () => {};
    const pending = new Promise<Response>((resolve) => {
      resolveFetch = resolve;
    });
    vi.stubGlobal(
      "fetch",
      vi.fn(() => pending),
    );

    renderDashboard();

    expect(screen.getAllByText(/loading your reminders/i).length).toBeGreaterThan(0);

    resolveFetch(jsonResponse([]));
    await screen.findByText("No reminders right now");
  });

  it("[AC-034] lists an unread reminder and lets me dismiss it, calling PATCH /notifications/{id}/read", async () => {
    const unread = notification();
    const fetchMock = vi.fn((url: string, init?: RequestInit) => {
      if (init?.method === "PATCH") {
        expect(url).toContain(`/notifications/${unread.id}/read`);
        return Promise.resolve(jsonResponse({ ...unread, is_read: true }));
      }
      return Promise.resolve(jsonResponse([unread]));
    });
    vi.stubGlobal("fetch", fetchMock);

    renderDashboard();

    const message = await screen.findByText(unread.message as string);
    expect(message).toBeInTheDocument();
    expect(screen.getByText("Unread")).toBeInTheDocument();

    const user = userEvent.setup();
    await user.click(screen.getByRole("button", { name: `Dismiss reminder ${unread.id}` }));

    await waitFor(() => {
      const patchCall = fetchMock.mock.calls.find((c) => (c[1] as RequestInit)?.method === "PATCH");
      expect(patchCall).toBeTruthy();
    });
    await waitFor(() => {
      expect(screen.queryByText(unread.message as string)).not.toBeInTheDocument();
    });
  });

  it("[AC-034] shows the empty-reminders message when GET /notifications returns none", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse([])));

    renderDashboard();

    expect(await screen.findByText("No reminders right now")).toBeInTheDocument();
    expect(
      screen.getByText(
        "When a due date comes close or a check-in slips past its cadence, the reminder appears here.",
      ),
    ).toBeInTheDocument();
  });

  it("[AC-034] shows an error state when GET /notifications fails and retries on request", async () => {
    const unread = notification();
    let notificationsCalls = 0;
    const fetchMock = vi.fn((url: string) => {
      if (url.includes("/dashboard/me")) {
        return Promise.resolve(jsonResponse({ goals: [], has_goals: false }));
      }
      notificationsCalls += 1;
      if (notificationsCalls === 1) return Promise.resolve(new Response(null, { status: 500 }));
      return Promise.resolve(jsonResponse([unread]));
    });
    vi.stubGlobal("fetch", fetchMock);

    renderDashboard();

    const alert = await screen.findByText(/couldn.t load your reminders/i);
    expect(alert).toBeInTheDocument();

    const user = userEvent.setup();
    await user.click(screen.getByRole("button", { name: /retry/i, hidden: true }));

    expect(await screen.findByText(unread.message as string)).toBeInTheDocument();
    expect(notificationsCalls).toBe(2);
  });

  it("[AC-034] surfaces an inline error and keeps the reminder when the dismiss call fails", async () => {
    const unread = notification();
    const fetchMock = vi.fn((url: string, init?: RequestInit) => {
      if (init?.method === "PATCH") return Promise.resolve(new Response(null, { status: 500 }));
      return Promise.resolve(jsonResponse([unread]));
    });
    vi.stubGlobal("fetch", fetchMock);

    renderDashboard();
    await screen.findByText(unread.message as string);

    const user = userEvent.setup();
    await user.click(screen.getByRole("button", { name: `Dismiss reminder ${unread.id}` }));

    expect(await screen.findByRole("alert")).toHaveTextContent(/couldn.t dismiss that reminder/i);
    expect(screen.getByText(unread.message as string)).toBeInTheDocument();
  });
});
