import React, { useEffect, useState } from "react";
import { api, Analytics, AlertItem, ForecastItem, RecommendationItem } from "../api";
import TrendChart from "./TrendChart";
import ForecastChart from "./ForecastChart";
import SentimentPie from "./SentimentPie";
import Alerts from "./Alerts";
import Recommendations from "./Recommendations";

export default function Dashboard() {
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [forecast, setForecast] = useState<ForecastItem[]>([]);
  const [recommendations, setRecommendations] = useState<RecommendationItem[]>([]);
  const [error, setError] = useState<string | null>(null);

  const loadAll = () => {
    api.getAnalytics().then(setAnalytics).catch((e) => setError(e.message));
    api.getAlerts().then(setAlerts).catch((e) => setError(e.message));
    api.getForecast().then(setForecast).catch((e) => setError(e.message));
    api.getRecommendations().then(setRecommendations).catch((e) => setError(e.message));
  };

  useEffect(() => { loadAll(); }, []);

  if (error) return <p style={{ color: "red" }}>Error loading dashboard: {error}. Is the backend running on port 8000?</p>;
  if (!analytics) return <p>Loading dashboard...</p>;

  return (
    <div>
      <div className="kpi-row">
        <div className="kpi-card"><div className="label">Total Complaints</div><div className="value">{analytics.total_complaints}</div></div>
        <div className="kpi-card"><div className="label">Top Category</div><div className="value">{analytics.top_category || "-"}</div></div>
        <div className="kpi-card"><div className="label">Active Alerts</div><div className="value">{alerts.length}</div></div>
        <div className="kpi-card"><div className="label">Recommendations</div><div className="value">{recommendations.length}</div></div>
      </div>

      <div className="grid-2">
        <TrendChart analytics={analytics} />
        <SentimentPie sentiment={analytics.sentiment_distribution} />
      </div>

      <ForecastChart forecast={forecast} />

      <div className="grid-2">
        <Alerts alerts={alerts} />
        <Recommendations recommendations={recommendations} />
      </div>

      <button className="primary" onClick={loadAll}>Refresh Dashboard</button>
    </div>
  );
}
