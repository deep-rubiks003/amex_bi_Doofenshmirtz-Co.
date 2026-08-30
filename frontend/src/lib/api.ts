const API_BASE = (process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000').replace(/\/$/, '');

export async function fetchWithFallback<T>(url: string, fallbackData: T): Promise<T> {
  try {
    const res = await fetch(`${API_BASE}${url}`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json'
      }
    });
    
    if (!res.ok) {
      throw new Error(`API returned ${res.status}`);
    }
    
    return await res.json() as T;
  } catch (error) {
    console.warn(`API fetch failed for ${url}, using fallback data. Error:`, error);
    return fallbackData;
  }
}

export async function postWithFallback<T, P>(url: string, payload: P, fallbackData: T): Promise<T> {
  try {
    const res = await fetch(`${API_BASE}${url}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(payload)
    });
    
    if (!res.ok) {
      throw new Error(`API returned ${res.status}`);
    }
    
    return await res.json() as T;
  } catch (error) {
    console.warn(`API post failed for ${url}, using fallback data. Error:`, error);
    return fallbackData;
  }
}

export type LlmHealthResult = {
  ok: boolean;
  status: 'healthy' | 'not_configured' | 'provider_error' | 'connection_error' | 'timeout';
  message: string;
  model: string;
  latency_ms: number;
  tokens?: number | null;
};

export async function checkLlmHealth(testMessage: string): Promise<LlmHealthResult> {
  try {
    const res = await fetch(`${API_BASE}/api/llm/health`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ test_message: testMessage }),
    });

    if (!res.ok) throw new Error(`Health check returned ${res.status}`);
    return await res.json() as LlmHealthResult;
  } catch (error) {
    if (error instanceof TypeError) {
      throw new Error('Backend unavailable. Start FastAPI on http://localhost:8000, then try again.');
    }
    throw error;
  }
}

export async function fetchInsights(personaName: string) {
  const res = await fetch(`${API_BASE}/api/insights?persona_name=${encodeURIComponent(personaName)}`);
  if (!res.ok) throw new Error(`Insights request returned ${res.status}`);
  return await res.json() as Array<Record<string, unknown>>;
}

export async function analyzeKpi(kpiName: string, personaName: string) {
  const res = await fetch(`${API_BASE}/api/analyze/${encodeURIComponent(kpiName)}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ persona_name: personaName }),
  });
  if (!res.ok) throw new Error(`Analysis request returned ${res.status}`);
  return await res.json() as {
    deterministic_insight: Record<string, unknown>;
    narrative: string;
    telemetry: Record<string, unknown>;
  };
}

export async function queryCopilot(question: string, personaName: string) {
  const res = await fetch(`${API_BASE}/api/copilot/query`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, persona_name: personaName }),
  });
  if (!res.ok) throw new Error(`Copilot request returned ${res.status}`);
  return await res.json() as { kpi: string; deterministic_insight: Record<string, unknown>; narrative: string; telemetry: Record<string, unknown> };
}

export async function sendFeedback(insightId: string, feedbackType: string, note = '') {
  const res = await fetch(`${API_BASE}/api/feedback`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ insight_id: insightId, feedback_type: feedbackType, note }),
  });
  if (!res.ok) throw new Error(`Feedback request returned ${res.status}`);
  return await res.json();
}

export async function saveAction(insightId: string, title: string, owner: string, status = 'accepted') {
  const res = await fetch(`${API_BASE}/api/actions`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ insight_id: insightId, title, owner, status }),
  });
  if (!res.ok) throw new Error('Could not save the action.');
  return await res.json() as Record<string, unknown>;
}

export async function fetchCatalog() {
  const [sources, context, kpis] = await Promise.all([
    fetch(`${API_BASE}/api/catalog/sources`).then((res) => res.json()),
    fetch(`${API_BASE}/api/catalog/context`).then((res) => res.json()),
    fetch(`${API_BASE}/api/catalog/kpis`).then((res) => res.json()),
  ]);
  return { sources, context, kpis } as {
    sources: Array<Record<string, unknown>>;
    context: Record<string, unknown>;
    kpis: Array<Record<string, unknown>>;
  };
}
