/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { useNavigate } from 'react-router-dom';
import { Compass, Server, Database, Shield, Terminal, Camera, Factory, Wifi, Globe, MonitorSmartphone, Radio, Lock } from 'lucide-react';

const CATEGORIES = [
  { icon: <Server size={28} />, title: 'Web Servers', desc: 'Apache, Nginx, IIS, LiteSpeed, Caddy', query: 'service:http', color: '#00e5ff', count: 'port:80 OR port:443' },
  { icon: <Database size={28} />, title: 'Databases', desc: 'MySQL, PostgreSQL, Redis, MongoDB, Elasticsearch', query: 'service:mysql OR service:redis OR service:mongodb', color: '#7c3aed' },
  { icon: <Terminal size={28} />, title: 'SSH Servers', desc: 'OpenSSH, Dropbear, libssh', query: 'port:22', color: '#10b981' },
  { icon: <Shield size={28} />, title: 'Vulnerable Devices', desc: 'Systems with known CVEs', query: 'has_vuln:true', color: '#f43f5e' },
  { icon: <Camera size={28} />, title: 'IP Cameras & Streams', desc: 'RTSP, webcams, surveillance', query: 'port:554', color: '#f59e0b' },
  { icon: <Factory size={28} />, title: 'Industrial Control (ICS)', desc: 'SCADA, Modbus, Siemens S7, DNP3', query: 'port:502 OR port:102', color: '#ef4444' },
  { icon: <Wifi size={28} />, title: 'IoT Devices', desc: 'MQTT brokers, smart devices', query: 'port:1883', color: '#06b6d4' },
  { icon: <Lock size={28} />, title: 'VPN Gateways', desc: 'OpenVPN, WireGuard, PPTP', query: 'port:1194 OR port:1723', color: '#8b5cf6' },
  { icon: <MonitorSmartphone size={28} />, title: 'Remote Desktop', desc: 'RDP, VNC, TeamViewer', query: 'port:3389 OR port:5900', color: '#ec4899' },
  { icon: <Globe size={28} />, title: 'DNS Servers', desc: 'Public DNS resolvers', query: 'port:53', color: '#14b8a6' },
  { icon: <Radio size={28} />, title: 'Mail Servers', desc: 'SMTP, POP3, IMAP', query: 'port:25 OR port:110 OR port:143', color: '#6366f1' },
  { icon: <Server size={28} />, title: 'Docker & K8s', desc: 'Docker API, Kubernetes', query: 'port:2375 OR port:6443', color: '#0ea5e9' },
];

export default function Explore() {
  const navigate = useNavigate();

  return (
    <div className="container" style={{ paddingTop: 32, paddingBottom: 60 }}>
      <div className="page-header">
        <h1 className="page-title" style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <Compass size={28} color="var(--cyan)" /> Explore
        </h1>
        <p className="page-subtitle">Browse internet-connected devices by category</p>
      </div>

      <div className="grid-3">
        {CATEGORIES.map((cat) => (
          <div key={cat.title} className="explore-card" onClick={() => navigate(`/search?q=${encodeURIComponent(cat.query)}`)}>
            <div className="explore-icon" style={{ background: `${cat.color}15`, color: cat.color }}>
              {cat.icon}
            </div>
            <div>
              <div className="explore-title">{cat.title}</div>
              <div className="explore-desc">{cat.desc}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Search tips */}
      <div className="card" style={{ marginTop: 40 }}>
        <h3 style={{ fontWeight: 700, marginBottom: 16 }}>🔍 Search Syntax Guide</h3>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
          {[
            { query: 'apache', desc: 'Search banners for "apache"' },
            { query: 'port:22', desc: 'Find devices with port 22 open' },
            { query: 'country:US', desc: 'Devices in the United States' },
            { query: 'service:redis', desc: 'Find Redis servers' },
            { query: 'product:nginx', desc: 'Find nginx servers' },
            { query: 'os:Linux', desc: 'Linux-based devices' },
            { query: 'has_vuln:true', desc: 'Devices with known CVEs' },
            { query: 'apache country:DE port:443', desc: 'Combine multiple filters' },
          ].map((tip) => (
            <div key={tip.query} style={{ display: 'flex', gap: 12, alignItems: 'center', padding: '8px 0' }}>
              <code style={{ fontFamily: 'var(--font-mono)', fontSize: '0.85rem', color: 'var(--cyan)', background: 'var(--bg-surface)', padding: '4px 10px', borderRadius: 'var(--radius-sm)', cursor: 'pointer', whiteSpace: 'nowrap' }}
                onClick={() => navigate(`/search?q=${encodeURIComponent(tip.query)}`)}>
                {tip.query}
              </code>
              <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>{tip.desc}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
