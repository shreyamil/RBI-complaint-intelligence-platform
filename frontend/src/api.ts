const BASE_URL = "http://localhost:8000";

export interface Analytics {
  total_complaints: number;
  top_category: string | null;
  sentiment_distribution: Record<string, number>;
  category_distribution: Record<string, number>;
  daily_trend: { date: string; count: number }[];
  weekly_trend: { week: string; count: number }[];
  monthly_trend: { month: string; count: number }[];
}

export interface AlertItem {
  category: string;
  current_week_count: number;
  previous_week_count: number;
  growth_percentage: number;
  risk_level: string;
}

export interface ForecastItem {
  category: string;
  forecast_date: string;
  predicted_count: number;
  horizon_days: number;
}

export interface RecommendationItem {
  category: string;
  risk_level: string;
  recommendation: string;
}

export interface PredictResult {
  category: string;
  confidence: number;
  sentiment: string;
}

async function getJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`);
  if (!res.ok) throw new Error(`${path} failed: ${res.status}`);
  return res.json();
}

export const api = {
  getAnalytics: () => getJSON<Analytics>("/analytics"),
  getAlerts: () => getJSON<AlertItem[]>("/alerts"),
  getForecast: () => getJSON<ForecastItem[]>("/forecast"),
  getRecommendations: () => getJSON<RecommendationItem[]>("/recommendations"),

  predictCategory: async (complaint_text: string): Promise<PredictResult> => {
    const res = await fetch(`${BASE_URL}/predict-category`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ complaint_text }),
    });
    if (!res.ok) throw new Error("predict-category failed");
    return res.json();
  },

  uploadCSV: async (file: File): Promise<{ message: string; rows_ingested: number; rows_skipped: number }> => {
    const form = new FormData();
    form.append("file", file);
    const res = await fetch(`${BASE_URL}/upload`, { method: "POST", body: form });
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.detail || `Upload failed: ${res.status}`);
    }
    return res.json();
  },

  loadSample: async (): Promise<{ message: string; rows_ingested: number; rows_skipped: number }> => {
    const res = await fetch(`${BASE_URL}/load-sample`, { method: "POST" });
    if (!res.ok) {
      const body = await res.json().catch(() => ({}));
      throw new Error(body.detail || `Load sample failed: ${res.status}`);
    }
    return res.json();
  },

  resetData: async (): Promise<{ message: string }> => {
    const res = await fetch(`${BASE_URL}/reset`, { method: "POST" });
    if (!res.ok) throw new Error("Reset failed");
    return res.json();
  },
};
