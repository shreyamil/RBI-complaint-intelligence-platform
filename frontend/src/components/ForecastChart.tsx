import React, { useMemo, useState } from "react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { ForecastItem } from "../api";

interface Props { forecast: ForecastItem[]; }

export default function ForecastChart({ forecast }: Props) {
  const categories = useMemo(() => Array.from(new Set(forecast.map((f) => f.category))), [forecast]);
  const [category, setCategory] = useState(categories[0] || "");
  const [horizon, setHorizon] = useState<7 | 30>(7);

  const data = forecast
    .filter((f) => f.category === category && f.horizon_days === horizon)
    .map((f) => ({ date: f.forecast_date, predicted: f.predicted_count }));

  return (
    <div className="panel">
      <h3>
        Forecast{" "}
        <select value={category} onChange={(e) => setCategory(e.target.value)}>
          {categories.map((c) => <option key={c} value={c}>{c}</option>)}
        </select>{" "}
        <select value={horizon} onChange={(e) => setHorizon(Number(e.target.value) as 7 | 30)}>
          <option value={7}>7-day</option>
          <option value={30}>30-day</option>
        </select>
      </h3>
      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" tick={{ fontSize: 11 }} />
          <YAxis />
          <Tooltip />
          <Line type="monotone" dataKey="predicted" stroke="#c0152f" strokeWidth={2} dot />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
