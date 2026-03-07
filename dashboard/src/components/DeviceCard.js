import React from 'react';

const typeIcon = { laptop: '💻', mobile: '📱', desktop: '🖥️' };

const statusColor = {
  healthy: '#22c55e',
  warning: '#f59e0b',
  critical: '#ef4444',
};

function DeviceCard({ device, onClick }) {
  const score = device.latest_metric?.health_score;
  const status = device.latest_metric?.health_status || 'unknown';
  const color = statusColor[status] || '#94a3b8';

  return (
    <div
      onClick={() => onClick && onClick(device)}
      style={{
        border: `2px solid ${color}`,
        borderRadius: 10,
        padding: '16px',
        cursor: 'pointer',
        background: '#fff',
        boxShadow: '0 2px 8px rgba(0,0,0,0.08)',
        transition: 'transform 0.15s',
      }}
      onMouseEnter={(e) => (e.currentTarget.style.transform = 'scale(1.02)')}
      onMouseLeave={(e) => (e.currentTarget.style.transform = 'scale(1)')}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
        <span style={{ fontSize: 28 }}>{typeIcon[device.device_type] || '🔧'}</span>
        <div>
          <div style={{ fontWeight: 700, fontSize: 16 }}>
            {device.hostname || device.device_id}
          </div>
          <div style={{ color: '#64748b', fontSize: 12 }}>
            {device.os} {device.os_version}
          </div>
        </div>
        {score != null && (
          <div
            style={{
              marginLeft: 'auto',
              background: color,
              color: '#fff',
              borderRadius: 20,
              padding: '4px 12px',
              fontWeight: 700,
              fontSize: 14,
            }}
          >
            {score.toFixed(0)}
          </div>
        )}
      </div>
      <div style={{ marginTop: 10, fontSize: 12, color: '#94a3b8' }}>
        Last seen: {new Date(device.last_seen).toLocaleString()}
      </div>
      {device.latest_metric && (
        <div style={{ display: 'flex', gap: 12, marginTop: 8, flexWrap: 'wrap' }}>
          {device.latest_metric.cpu_percent != null && (
            <Chip label="CPU" value={device.latest_metric.cpu_percent} />
          )}
          {device.latest_metric.memory_percent != null && (
            <Chip label="RAM" value={device.latest_metric.memory_percent} />
          )}
          {device.latest_metric.disk_percent != null && (
            <Chip label="Disk" value={device.latest_metric.disk_percent} />
          )}
        </div>
      )}
    </div>
  );
}

function Chip({ label, value }) {
  return (
    <span style={{ fontSize: 12, background: '#f1f5f9', borderRadius: 6, padding: '2px 8px' }}>
      {label}: <strong>{value.toFixed(0)}%</strong>
    </span>
  );
}

export default DeviceCard;
