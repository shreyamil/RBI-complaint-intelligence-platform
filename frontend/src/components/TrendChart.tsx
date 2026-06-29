import React, { useState } from "react";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { Analytics } from "../api";

interface Props { analytics: Analytics; }

type Granularity = "daily" | "weekly" | "monthly";

export default function TrendChart({ analytics }: Props) {
  const [granularity, setGranularity] = useState<Granularity>("weekly");

  const dataMap: Record<Granularity, { x: string; count: number }[]> = {
    daily: analytics.daily_trend.map((d) => ({ x: d.date, count: d.count })),
    weekly: analytics.weekly_trend.map((d) => ({ x: d.week, count: d.count })),
    monthly: analytics.monthly_trend.map((d) => ({ x: d.month, count: d.count })),
  };

  return (
    <div className="panel">
      <h3>
        Complaint Trend ({granularity}){" "}
        <select value={granularity} onChange={(e) => setGranularity(e.target.value as Granularity)}>
          <option value="daily">Daily</option>
          <option value="weekly">Weekly</option>
          <option value="monthly">Monthly</option>
        </select>
      </h3>
      <ResponsiveContainer width="100%" height={260}>
        <LineChart data={dataMap[granularity]}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="x" tick={{ fontSize: 11 }} />
          <YAxis />
          <Tooltip />
          <Line type="monotone" dataKey="count" stroke="#0b3d91" strokeWidth={2} dot={false} />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
