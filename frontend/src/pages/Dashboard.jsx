/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { useState, useEffect } from 'react';
import { BarChart3, Server, Globe, Wifi, Shield, TrendingUp } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { statsAPI } from '../utils/api';
import { formatNumber } from '../utils/formatters';

const COLORS = ['#00e5ff', '#7c3aed', '#f43f5e', '#10b981', '#f59e0b', '#6366f1', '#ec4899', '#14b8a6', '#8b5cf6', '#06b6d4'];

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    statsAPI.get()
      .then((res) => setStats(res.data))
      .catch(() => setStats(null))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="loading-page"><div className="loading-spinner" /></div>;

  const summary = stats?.summary || {};
  const counters = [
    { label: 'Devices', value: summary.total_devices || 0, icon: <Server size={22} />, color: 'var(--cyan)' },
    { label: 'Open Ports', value: summary.total_ports || 0, icon: <Wifi size={22} />, color: 'var(--purple)' },
    { label: 'Services', value: summary.total_services || 0, icon: <TrendingUp size={22} />, color: 'var(--green)' },
    { label: 'Countries', value: summary.countries || 0, icon: <Globe size={22} />, color: 'var(--amber)' },
    { label: 'Vulnerabilities', value: summary.total_vulns || 0, icon: <Shield size={22} />, color: 'var(--pink)' },
  ];

  const portData = (stats?.top_ports || []).map((p) => ({ name: p.name, count: p.count }));
  const serviceData = (stats?.top_services || []).map((s) => ({ name: s.name, value: s.count }));
  const countryData = (stats?.top_countries || []).map((c) => ({ name: c.name, value: c.count }));

  const CustomTooltip = ({ active, payload, label }) => {
    if (!active || !payload?.length) return null;
    return (
      <div style={{ background: 'var(--bg-card)', border: '1px solid var(--border)', borderRadius: 8, padding: '10px 14px', fontSize: '0.85rem' }}>
        <div style={{ fontWeight: 700, color: 'var(--cyan)' }}>{label || payload[0].name}</div>
        <div style={{ color: 'var(--text-secondary)' }}>{payload[0].value} devices</div>
      </div>
    );
  };

  return (
    <div className="container" style={{ paddingTop: 32, paddingBottom: 60 }}>
      <div className="page-header">
        <h1 className="page-title" style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <BarChart3 size={28} color="var(--cyan)" /> Dashboard
        </h1>
        <p className="page-subtitle">Global statistics and analytics</p>
      </div>

      {/* Stat counters */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5, 1fr)', gap: 16, marginBottom: 32 }}>
        {counters.map((c) => (
          <div key={c.label} className="stat-card">
            <div style={{ color: c.color, marginBottom: 8 }}>{c.icon}</div>
            <div className="stat-value" style={{ color: c.color }}>{formatNumber(c.value)}</div>
            <div className="stat-label">{c.label}</div>
          </div>
        ))}
      </div>

      <div className="grid-2" style={{ marginBottom: 24 }}>
        {/* Top Ports chart */}
        <div className="card">
          <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: 20 }}>Top Ports</h3>
          {portData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <BarChart data={portData} layout="vertical" margin={{ left: 10 }}>
                <XAxis type="number" tick={{ fill: '#8888a0', fontSize: 12 }} axisLine={false} tickLine={false} />
                <YAxis type="category" dataKey="name" tick={{ fill: '#e8e8f0', fontSize: 12, fontFamily: 'JetBrains Mono' }} axisLine={false} tickLine={false} width={60} />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="count" fill="url(#barGrad)" radius={[0, 4, 4, 0]} />
                <defs><linearGradient id="barGrad" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stopColor="#7c3aed" /><stop offset="100%" stopColor="#00e5ff" /></linearGradient></defs>
              </BarChart>
            </ResponsiveContainer>
          ) : <div className="empty-state" style={{ padding: 40 }}><p>No data yet</p></div>}
        </div>

        {/* Services pie */}
        <div className="card">
          <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: 20 }}>Services Distribution</h3>
          {serviceData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie data={serviceData} cx="50%" cy="50%" innerRadius={60} outerRadius={110} dataKey="value" paddingAngle={2} label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`} labelLine={{ stroke: '#555570' }}>
                  {serviceData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                </Pie>
                <Tooltip content={<CustomTooltip />} />
              </PieChart>
            </ResponsiveContainer>
          ) : <div className="empty-state" style={{ padding: 40 }}><p>No data yet</p></div>}
        </div>
      </div>

      {/* Top countries & products */}
      <div className="grid-2">
        <div className="card">
          <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: 16 }}>Top Countries</h3>
          {(stats?.top_countries || []).map((c, i) => (
            <div key={c.name} style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '8px 0', borderBottom: '1px solid var(--border)' }}>
              <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', width: 20, fontSize: '0.8rem' }}>{i + 1}</span>
              <span className="chip chip-country">{c.name}</span>
              <div style={{ flex: 1, height: 6, background: 'var(--bg-surface)', borderRadius: 3 }}>
                <div style={{ height: '100%', width: `${c.percentage}%`, background: 'linear-gradient(90deg, var(--cyan), var(--purple))', borderRadius: 3 }} />
              </div>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: 'var(--text-muted)' }}>{c.count}</span>
            </div>
          ))}
          {!(stats?.top_countries?.length) && <p style={{ color: 'var(--text-muted)', padding: 20, textAlign: 'center' }}>No data</p>}
        </div>
        <div className="card">
          <h3 style={{ fontSize: '1rem', fontWeight: 700, marginBottom: 16 }}>Top Products</h3>
          {(stats?.top_products || []).map((p, i) => (
            <div key={p.name} style={{ display: 'flex', alignItems: 'center', gap: 12, padding: '8px 0', borderBottom: '1px solid var(--border)' }}>
              <span style={{ fontFamily: 'var(--font-mono)', color: 'var(--text-muted)', width: 20, fontSize: '0.8rem' }}>{i + 1}</span>
              <span style={{ flex: 1, fontSize: '0.9rem' }}>{p.name}</span>
              <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: 'var(--text-muted)' }}>{p.count}</span>
            </div>
          ))}
          {!(stats?.top_products?.length) && <p style={{ color: 'var(--text-muted)', padding: 20, textAlign: 'center' }}>No data</p>}
        </div>
      </div>
    </div>
  );
}
