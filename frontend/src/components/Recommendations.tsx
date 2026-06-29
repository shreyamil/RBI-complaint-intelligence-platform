import React from "react";
import { RecommendationItem } from "../api";

interface Props { recommendations: RecommendationItem[]; }

export default function Recommendations({ recommendations }: Props) {
  return (
    <div className="panel">
      <h3>Policy Recommendations</h3>
      {recommendations.length === 0 ? (
        <p>No active recommendations at this time.</p>
      ) : (
        <table>
          <thead>
            <tr><th>Category</th><th>Risk</th><th>Recommendation</th></tr>
          </thead>
          <tbody>
            {recommendations.map((r, i) => (
              <tr key={i}>
                <td>{r.category}</td>
                <td><span className={`badge ${r.risk_level}`}>{r.risk_level}</span></td>
                <td>{r.recommendation}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
