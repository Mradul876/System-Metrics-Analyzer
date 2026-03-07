import React from 'react';

const severityStyle = {
  critical: { background: '#fee2e2', color: '#991b1b', border: '1px solid #fca5a5' },
  warning: { background: '#fef9c3', color: '#92400e', border: '1px solid #fde68a' },
  info: { background: '#dbeafe', color: '#1e40af', border: '1px solid #93c5fd' },
};

const categoryIcon = {
  cpu: '🖥️',
  memory: '💾',
  disk: '💿',
  battery: '🔋',
  network: '🌐',
  gpu: '🎮',
  general: '✅',
};

function Recommendations({ recommendations }) {
  if (!recommendations || recommendations.length === 0) {
    return <p style={{ color: '#94a3b8' }}>No recommendations available.</p>;
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
      {recommendations.map((rec, i) => {
        const style = severityStyle[rec.severity] || severityStyle.info;
        return (
          <div
            key={rec.id || i}
            style={{
              ...style,
              borderRadius: 8,
              padding: '12px 16px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 4 }}>
              <span>{categoryIcon[rec.category] || '📌'}</span>
              <strong style={{ fontSize: 14 }}>{rec.title}</strong>
              <span
                style={{
                  marginLeft: 'auto',
                  fontSize: 11,
                  fontWeight: 700,
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                }}
              >
                {rec.severity}
              </span>
            </div>
            <p style={{ margin: 0, fontSize: 13 }}>{rec.description}</p>
            {rec.timestamp && (
              <div style={{ fontSize: 11, marginTop: 4, opacity: 0.7 }}>
                {new Date(rec.timestamp).toLocaleString()}
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}

export default Recommendations;
