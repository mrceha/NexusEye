/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { useNavigate } from 'react-router-dom';
import { Shield, MapPin, Clock } from 'lucide-react';
import { countryFlag, timeAgo } from '../utils/formatters';

export default function DeviceCard({ device }) {
  const navigate = useNavigate();
  const { ip, hostnames, ports, services, products, geo, vulns, os, last_scan } = device;

  return (
    <div className="device-card" onClick={() => navigate(`/device/${ip}`)}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <div className="device-ip">{ip}</div>
          {hostnames?.[0] && <div className="device-hostname">{hostnames[0]}</div>}
        </div>
        {os && <span className="chip chip-os">{os}</span>}
      </div>

      <div className="device-ports">
        {(ports || []).slice(0, 8).map((p) => (
          <span key={p.port} className="chip chip-port">{p.port}/{p.service || p.protocol}</span>
        ))}
        {ports?.length > 8 && (
          <span className="chip" style={{ background: 'rgba(255,255,255,0.05)', color: 'var(--text-muted)' }}>
            +{ports.length - 8} more
          </span>
        )}
      </div>

      <div className="device-meta">
        {(services || []).slice(0, 4).map((s) => (
          <span key={s} className="chip chip-service">{s}</span>
        ))}
        {(products || []).slice(0, 2).map((p) => (
          <span key={p} className="chip" style={{ background: 'rgba(255,255,255,0.05)', color: 'var(--text-secondary)', fontSize: '0.7rem' }}>{p}</span>
        ))}
      </div>

      <div className="device-footer">
        <div className="device-geo">
          {geo?.country_code && (
            <>
              <span>{countryFlag(geo.country_code)}</span>
              <span>{geo.city ? `${geo.city}, ` : ''}{geo.country || geo.country_code}</span>
            </>
          )}
          {!geo?.country_code && <span style={{ color: 'var(--text-muted)' }}>Unknown location</span>}
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <div className={`device-vulns ${vulns?.length ? 'has-vulns' : 'no-vulns'}`}>
            <Shield size={13} />
            {vulns?.length || 0} vulns
          </div>
          {last_scan && (
            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', display: 'flex', alignItems: 'center', gap: 3 }}>
              <Clock size={11} /> {timeAgo(last_scan)}
            </span>
          )}
        </div>
      </div>
    </div>
  );
}
