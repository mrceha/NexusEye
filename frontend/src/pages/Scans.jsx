/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { useState } from 'react';
import { Radar, Play, Plus, Clock, CheckCircle, XCircle, Loader } from 'lucide-react';
import { scanAPI } from '../utils/api';
import { statusColor, timeAgo } from '../utils/formatters';
import { useEffect } from 'react';

export default function Scans() {
  const [scans, setScans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ name: '', targets: '', ports: '', scan_type: 'standard' });
  const [submitting, setSubmitting] = useState(false);

  const loadScans = () => {
    scanAPI.list({ limit: 50 })
      .then((res) => setScans(res.data))
      .catch(() => setScans([]))
      .finally(() => setLoading(false));
  };

  useEffect(() => { loadScans(); const i = setInterval(loadScans, 5000); return () => clearInterval(i); }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await scanAPI.create(form);
      setShowForm(false);
      setForm({ name: '', targets: '', ports: '', scan_type: 'standard' });
      loadScans();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to create scan');
    } finally {
      setSubmitting(false);
    }
  };

  const StatusIcon = ({ status }) => {
    if (status === 'completed') return <CheckCircle size={14} color="var(--green)" />;
    if (status === 'running') return <Loader size={14} color="var(--cyan)" className="pulse" />;
    if (status === 'failed') return <XCircle size={14} color="var(--pink)" />;
    return <Clock size={14} color="var(--amber)" />;
  };

  return (
    <div className="container" style={{ paddingTop: 32, paddingBottom: 60 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 32 }}>
        <div className="page-header" style={{ padding: 0 }}>
          <h1 className="page-title" style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <Radar size={28} color="var(--cyan)" /> Scan Management
          </h1>
          <p className="page-subtitle">Launch and monitor network scans</p>
        </div>
        <button className="btn btn-primary" onClick={() => setShowForm(!showForm)}>
          <Plus size={16} /> New Scan
        </button>
      </div>

      {/* New scan form */}
      {showForm && (
        <div className="card fade-in" style={{ marginBottom: 24 }}>
          <h3 style={{ marginBottom: 20, fontWeight: 700 }}>Create New Scan</h3>
          <form onSubmit={handleSubmit} style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
            <div className="form-group">
              <label className="form-label">Scan Name</label>
              <input className="form-input" placeholder="My network scan" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
            </div>
            <div className="form-group">
              <label className="form-label">Scan Type</label>
              <select className="form-select" value={form.scan_type} onChange={(e) => setForm({ ...form, scan_type: e.target.value })}>
                <option value="quick">Quick (Top 100 ports)</option>
                <option value="standard">Standard (Top 1000 ports)</option>
                <option value="deep">Deep (All 65535 ports)</option>
                <option value="custom">Custom</option>
              </select>
            </div>
            <div className="form-group" style={{ gridColumn: '1 / -1' }}>
              <label className="form-label">Targets *</label>
              <input className="form-input" placeholder="192.168.1.0/24, 10.0.0.1" required value={form.targets} onChange={(e) => setForm({ ...form, targets: e.target.value })} />
            </div>
            {form.scan_type === 'custom' && (
              <div className="form-group" style={{ gridColumn: '1 / -1' }}>
                <label className="form-label">Custom Ports</label>
                <input className="form-input" placeholder="22,80,443,1000-2000" value={form.ports} onChange={(e) => setForm({ ...form, ports: e.target.value })} />
              </div>
            )}
            <div style={{ gridColumn: '1 / -1', display: 'flex', gap: 8, justifyContent: 'flex-end' }}>
              <button type="button" className="btn btn-secondary" onClick={() => setShowForm(false)}>Cancel</button>
              <button type="submit" className="btn btn-primary" disabled={submitting}>
                <Play size={14} /> {submitting ? 'Launching...' : 'Launch Scan'}
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Scans list */}
      {loading ? <div className="loading-page"><div className="loading-spinner" /></div> : (
        <div className="table-container">
          <table>
            <thead><tr><th>Name</th><th>Targets</th><th>Type</th><th>Status</th><th>Progress</th><th>Devices</th><th>Created</th></tr></thead>
            <tbody>
              {scans.length > 0 ? scans.map((scan) => {
                const progress = scan.total_hosts > 0 ? Math.round((scan.scanned_hosts / scan.total_hosts) * 100) : 0;
                return (
                  <tr key={scan.id}>
                    <td style={{ fontWeight: 600 }}>{scan.name || 'Untitled'}</td>
                    <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', maxWidth: 200, overflow: 'hidden', textOverflow: 'ellipsis' }}>{scan.targets}</td>
                    <td><span className="chip chip-service">{scan.scan_type}</span></td>
                    <td>
                      <span style={{ display: 'flex', alignItems: 'center', gap: 6, color: statusColor(scan.status) }}>
                        <StatusIcon status={scan.status} /> {scan.status}
                      </span>
                    </td>
                    <td style={{ minWidth: 120 }}>
                      <div className="progress-bar"><div className="progress-fill" style={{ width: `${progress}%` }} /></div>
                      <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>{scan.scanned_hosts}/{scan.total_hosts} hosts</span>
                    </td>
                    <td style={{ fontFamily: 'var(--font-mono)', fontWeight: 600, color: 'var(--cyan)' }}>{scan.devices_found}</td>
                    <td style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>{timeAgo(scan.created_at)}</td>
                  </tr>
                );
              }) : (
                <tr><td colSpan={7} style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>No scans yet. Click "New Scan" to get started.</td></tr>
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
