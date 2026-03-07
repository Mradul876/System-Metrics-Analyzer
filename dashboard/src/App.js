import React, { useCallback, useEffect, useState } from 'react';
import { getDevice, getDeviceRecommendations, getDevices } from './api/client';
import DeviceCard from './components/DeviceCard';
import MetricsChart from './components/MetricsChart';
import Recommendations from './components/Recommendations';

function App() {
  const [devices, setDevices] = useState([]);
  const [selected, setSelected] = useState(null);
  const [detail, setDetail] = useState(null);
  const [recs, setRecs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchDevices = useCallback(async () => {
    try {
      setError(null);
      const data = await getDevices();
      setDevices(data);
    } catch (e) {
      setError('Cannot reach backend. Is it running?');
    }
  }, []);

  useEffect(() => {
    fetchDevices();
    const interval = setInterval(fetchDevices, 30000);
    return () => clearInterval(interval);
  }, [fetchDevices]);

  const handleSelectDevice = async (device) => {
    setSelected(device);
    setLoading(true);
    try {
      const [deviceDetail, deviceRecs] = await Promise.all([
        getDevice(device.device_id),
        getDeviceRecommendations(device.device_id),
      ]);
      setDetail(deviceDetail);
      setRecs(deviceRecs);
    } catch (e) {
      setError('Failed to load device details.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ fontFamily: 'Inter, system-ui, sans-serif', minHeight: '100vh', background: '#f8fafc' }}>
      {/* Header */}
      <header
        style={{
          background: 'linear-gradient(135deg, #4f46e5, #7c3aed)',
          color: '#fff',
          padding: '16px 32px',
          display: 'flex',
          alignItems: 'center',
          gap: 12,
          boxShadow: '0 2px 8px rgba(0,0,0,0.15)',
        }}
      >
        <span style={{ fontSize: 28 }}>⚡</span>
        <div>
          <h1 style={{ margin: 0, fontSize: 22, fontWeight: 700 }}>Universal Performance Recommender</h1>
          <p style={{ margin: 0, fontSize: 13, opacity: 0.8 }}>Real-time device metrics &amp; AI recommendations</p>
        </div>
        <button
          onClick={fetchDevices}
          style={{
            marginLeft: 'auto',
            background: 'rgba(255,255,255,0.2)',
            border: 'none',
            color: '#fff',
            borderRadius: 8,
            padding: '8px 16px',
            cursor: 'pointer',
            fontWeight: 600,
          }}
        >
          🔄 Refresh
        </button>
      </header>

      <div style={{ display: 'flex', height: 'calc(100vh - 70px)' }}>
        {/* Sidebar */}
        <aside
          style={{
            width: 320,
            padding: 16,
            overflowY: 'auto',
            borderRight: '1px solid #e2e8f0',
            background: '#fff',
          }}
        >
          <h2 style={{ fontSize: 15, color: '#64748b', margin: '0 0 12px', fontWeight: 600 }}>
            DEVICES ({devices.length})
          </h2>
          {error && (
            <div style={{ background: '#fee2e2', color: '#991b1b', borderRadius: 8, padding: 12, marginBottom: 12 }}>
              {error}
            </div>
          )}
          {devices.length === 0 && !error && (
            <p style={{ color: '#94a3b8', fontSize: 13 }}>No devices registered yet.</p>
          )}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
            {devices.map((d) => (
              <DeviceCard
                key={d.id}
                device={d}
                onClick={handleSelectDevice}
              />
            ))}
          </div>
        </aside>

        {/* Main content */}
        <main style={{ flex: 1, padding: 24, overflowY: 'auto' }}>
          {!selected && (
            <div style={{ textAlign: 'center', marginTop: 80, color: '#94a3b8' }}>
              <div style={{ fontSize: 64 }}>📊</div>
              <h2 style={{ fontWeight: 400 }}>Select a device to view details</h2>
            </div>
          )}

          {selected && (
            <>
              <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 24 }}>
                <h2 style={{ margin: 0 }}>{detail?.hostname || selected.device_id}</h2>
                <span style={{ color: '#64748b', fontSize: 14 }}>
                  {selected.os} {selected.os_version}
                </span>
              </div>

              {loading && <p style={{ color: '#94a3b8' }}>Loading…</p>}

              {!loading && detail && (
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24 }}>
                  {/* Metrics chart */}
                  <div
                    style={{
                      background: '#fff',
                      borderRadius: 12,
                      padding: 20,
                      boxShadow: '0 1px 4px rgba(0,0,0,0.07)',
                      gridColumn: '1 / -1',
                    }}
                  >
                    <h3 style={{ margin: '0 0 16px', fontSize: 16 }}>📈 Metrics History</h3>
                    <MetricsChart metrics={detail.metrics} />
                  </div>

                  {/* Recommendations */}
                  <div
                    style={{
                      background: '#fff',
                      borderRadius: 12,
                      padding: 20,
                      boxShadow: '0 1px 4px rgba(0,0,0,0.07)',
                      gridColumn: '1 / -1',
                    }}
                  >
                    <h3 style={{ margin: '0 0 16px', fontSize: 16 }}>💡 Recommendations</h3>
                    <Recommendations recommendations={recs} />
                  </div>
                </div>
              )}
            </>
          )}
        </main>
      </div>
    </div>
  );
}

export default App;
