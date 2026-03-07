import React, { useState } from 'react';
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';

const METRICS = [
  { key: 'cpu_percent', label: 'CPU %', color: '#6366f1' },
  { key: 'memory_percent', label: 'Memory %', color: '#f59e0b' },
  { key: 'disk_percent', label: 'Disk %', color: '#10b981' },
];

const RANGES = [
  { label: '1h', minutes: 60 },
  { label: '6h', minutes: 360 },
  { label: '24h', minutes: 1440 },
];

function MetricsChart({ metrics }) {
  const [rangeIndex, setRangeIndex] = useState(0);

  const cutoff = new Date(Date.now() - RANGES[rangeIndex].minutes * 60 * 1000);
  const filtered = (metrics || [])
    .filter((m) => new Date(m.timestamp) >= cutoff)
    .sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp))
    .map((m) => ({
      ...m,
      time: new Date(m.timestamp).toLocaleTimeString(),
    }));

  return (
    <div>
      <div style={{ display: 'flex', gap: 8, marginBottom: 12 }}>
        {RANGES.map((r, i) => (
          <button
            key={r.label}
            onClick={() => setRangeIndex(i)}
            style={{
              padding: '4px 12px',
              borderRadius: 6,
              border: 'none',
              background: i === rangeIndex ? '#6366f1' : '#e2e8f0',
              color: i === rangeIndex ? '#fff' : '#334155',
              cursor: 'pointer',
              fontWeight: i === rangeIndex ? 700 : 400,
            }}
          >
            {r.label}
          </button>
        ))}
      </div>

      {filtered.length === 0 ? (
        <p style={{ color: '#94a3b8' }}>No data in this time range.</p>
      ) : (
        <ResponsiveContainer width="100%" height={280}>
          <LineChart data={filtered}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
            <XAxis dataKey="time" tick={{ fontSize: 11 }} />
            <YAxis domain={[0, 100]} tick={{ fontSize: 11 }} unit="%" />
            <Tooltip formatter={(v) => `${v.toFixed(1)}%`} />
            <Legend />
            {METRICS.map((m) => (
              <Line
                key={m.key}
                type="monotone"
                dataKey={m.key}
                name={m.label}
                stroke={m.color}
                dot={false}
                strokeWidth={2}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}

export default MetricsChart;
