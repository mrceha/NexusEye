/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { MapPin, Shield, Clock, Globe, Server, Terminal, ExternalLink, Copy } from 'lucide-react';
import { deviceAPI } from '../utils/api';
import { countryFlag, timeAgo, severityColor } from '../utils/formatters';

export default function DeviceDetail() {
  const { ip } = useParams();
  const [device, setDevice] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('ports');

  useEffect(() => {
    deviceAPI.get(ip)
      .then((res) => setDevice(res.data))
      .catch(() => setDevice(null))
      .finally(() => setLoading(false));
  }, [ip]);

  if (loading) return <div className="loading-page"><div className="loading-spinner" /></div>;
  if (!device) return (
    <div className="container" style={{ paddingTop: 60 }}>
      <div className="empty-state"><div className="empty-icon">🔍</div><div className="empty-title">Device not found</div></div>
    </div>
  );

  const { hostnames, ports, geo, vulns, os, services, products, last_scan } = device;
  const tabs = ['ports', 'banners', 'vulnerabilities'];

  return (
    <div className="container" style={{ paddingTop: 32, paddingBottom: 60 }}>
      <div className="fade-in">
        {/* Header */}
        <div className="card" style={{ marginBottom: 24 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: 16 }}>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                <h1 style={{ fontFamily: 'var(--font-mono)', fontSize: '1.8rem', fontWeight: 800, color: 'var(--cyan)' }}>{ip}</h1>
                <button className="btn btn-ghost btn-sm" onClick={() => navigator.clipboard.writeText(ip)} title="Copy IP"><Copy size={14} /></button>
              </div>
              {hostnames?.[0] && <p style={{ color: 'var(--text-secondary)', marginTop: 4, fontFamily: 'var(--font-mono)' }}>{hostnames.join(', ')}</p>}
              <div style={{ display: 'flex', gap: 8, marginTop: 12, flexWrap: 'wrap' }}>
                {os && <span className="chip chip-os">{os}</span>}
                {services?.map((s) => <span key={s} className="chip chip-service">{s}</span>)}
              </div>
            </div>
            <div style={{ textAlign: 'right' }}>
              {geo?.country_code && (
                <div style={{ display: 'flex', alignItems: 'center', gap: 8, justifyContent: 'flex-end', marginBottom: 8 }}>
                  <MapPin size={14} color="var(--text-muted)" />
                  <span style={{ fontSize: '0.9rem' }}>
                    {countryFlag(geo.country_code)} {geo.city ? `${geo.city}, ` : ''}{geo.country}
                  </span>
                </div>
              )}
              {geo?.isp && <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>ISP: {geo.isp}</p>}
              {geo?.asn && <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>ASN: {geo.asn}</p>}
              {last_scan && (
                <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', marginTop: 4, display: 'flex', alignItems: 'center', gap: 4, justifyContent: 'flex-end' }}>
                  <Clock size={12} /> Last scanned {timeAgo(last_scan)}
                </p>
              )}
            </div>
          </div>
        </div>

        {/* Tabs */}
        <div className="tabs">
          {tabs.map((t) => (
            <button key={t} className={`tab ${activeTab === t ? 'active' : ''}`} onClick={() => setActiveTab(t)}>
              {t === 'ports' && <><Server size={14} style={{ marginRight: 4 }} /> Ports & Services ({ports?.length || 0})</>}
              {t === 'banners' && <><Terminal size={14} style={{ marginRight: 4 }} /> Banners</>}
              {t === 'vulnerabilities' && <><Shield size={14} style={{ marginRight: 4 }} /> Vulnerabilities ({vulns?.length || 0})</>}
            </button>
          ))}
        </div>

        {/* Ports Tab */}
        {activeTab === 'ports' && (
          <div className="table-container">
            <table>
              <thead><tr><th>Port</th><th>Protocol</th><th>Service</th><th>Product</th><th>Version</th></tr></thead>
              <tbody>
                {(ports || []).map((p) => (
                  <tr key={p.port}>
                    <td><span className="chip chip-port">{p.port}</span></td>
                    <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem' }}>{p.protocol}</td>
                    <td style={{ fontWeight: 600 }}>{p.service || '—'}</td>
                    <td style={{ color: 'var(--text-secondary)' }}>{p.product || '—'}</td>
                    <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: 'var(--text-muted)' }}>{p.version || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Banners Tab */}
        {activeTab === 'banners' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
            {(ports || []).filter((p) => p.banner).map((p) => (
              <div key={p.port} className="card" style={{ padding: 0, overflow: 'hidden' }}>
                <div style={{ padding: '12px 16px', background: 'var(--bg-surface)', borderBottom: '1px solid var(--border)', display: 'flex', justifyContent: 'space-between' }}>
                  <span style={{ fontWeight: 700 }}>Port <span style={{ color: 'var(--cyan)' }}>{p.port}</span> — {p.service || 'unknown'}</span>
                  <button className="btn btn-ghost btn-sm" onClick={() => navigator.clipboard.writeText(p.banner)}><Copy size={12} /> Copy</button>
                </div>
                <div className="banner-viewer">{p.banner}</div>
              </div>
            ))}
            {!(ports || []).some((p) => p.banner) && <div className="empty-state"><div className="empty-title">No banners captured</div></div>}
          </div>
        )}

        {/* Vulns Tab */}
        {activeTab === 'vulnerabilities' && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
            {(vulns || []).length > 0 ? vulns.map((v) => (
              <div key={v.cve_id} className="card" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                    <span style={{ fontFamily: 'var(--font-mono)', fontWeight: 700, color: severityColor(v.severity) }}>{v.cve_id}</span>
                    <span className={`severity severity-${v.severity}`}>{v.severity}</span>
                    {v.cvss_score && <span style={{ fontFamily: 'var(--font-mono)', fontSize: '0.8rem', color: 'var(--text-muted)' }}>CVSS {v.cvss_score}</span>}
                  </div>
                  {v.summary && <p style={{ color: 'var(--text-secondary)', fontSize: '0.85rem', marginTop: 6 }}>{v.summary}</p>}
                </div>
                {v.references?.[0] && (
                  <a href={v.references[0]} target="_blank" rel="noreferrer" className="btn btn-ghost btn-sm"><ExternalLink size={14} /> NVD</a>
                )}
              </div>
            )) : (
              <div className="empty-state" style={{ padding: 40 }}>
                <Shield size={40} style={{ color: 'var(--green)', marginBottom: 12 }} />
                <div className="empty-title" style={{ color: 'var(--green)' }}>No vulnerabilities detected</div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
