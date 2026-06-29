import React from "react";
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from "recharts";

interface Props { sentiment: Record<string, number>; }

const COLORS: Record<string, string> = {
  Positive: "#2e9e44",
  Neutral: "#999999",
  Negative: "#c0152f",
};

export default function SentimentPie({ sentiment }: Props) {
  const data = Object.entries(sentiment).map(([name, value]) => ({ name, value }));

  return (
    <div className="panel">
      <h3>Sentiment Distribution</h3>
      <ResponsiveContainer width="100%" height={260}>
        <PieChart>
          <Pie data={data} dataKey="value" nameKey="name" outerRadius={90} label>
            {data.map((d) => <Cell key={d.name} fill={COLORS[d.name] || "#0b3d91"} />)}
          </Pie>
          <Tooltip />
          <Legend />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}
