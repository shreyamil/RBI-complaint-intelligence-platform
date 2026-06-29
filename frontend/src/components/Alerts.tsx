import React from "react";
import { AlertItem } from "../api";

interface Props { alerts: AlertItem[]; }

export default function Alerts({ alerts }: Props) {
  return (
    <div className="panel">
      <h3>Active Alerts (weekly growth &gt; 30%)</h3>
      {alerts.length === 0 ? (
        <p>No emerging issues detected this week.</p>
      ) : (
        <table>
          <thead>
            <tr>
              <th>Category</th><th>Prev. Week</th><th>Current Week</th><th>Growth</th><th>Risk</th>
            </tr>
          </thead>
          <tbody>
            {alerts.map((a) => (
              <tr key={a.category}>
                <td>{a.category}</td>
                <td>{a.previous_week_count}</td>
                <td>{a.current_week_count}</td>
                <td>{a.growth_percentage.toFixed(1)}%</td>
                <td><span className={`badge ${a.risk_level}`}>{a.risk_level}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
