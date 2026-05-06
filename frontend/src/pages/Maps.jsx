/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { useState, useEffect, useRef } from 'react';
import { Globe as GlobeIcon, Maximize2, ZoomIn, ZoomOut } from 'lucide-react';
import { statsAPI } from '../utils/api';

export default function Maps() {
  const [points, setPoints] = useState([]);
  const [loading, setLoading] = useState(true);
  const canvasRef = useRef(null);
  const [rotation, setRotation] = useState(0);
  const [hoveredPoint, setHoveredPoint] = useState(null);

  useEffect(() => {
    statsAPI.geo()
      .then((res) => setPoints(res.data.points || []))
      .catch(() => setPoints([]))
      .finally(() => setLoading(false));
  }, []);

  // Animate rotation
  useEffect(() => {
    const interval = setInterval(() => setRotation((r) => (r + 0.3) % 360), 50);
    return () => clearInterval(interval);
  }, []);

  // Canvas globe rendering
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const w = canvas.width = canvas.offsetWidth * 2;
    const h = canvas.height = canvas.offsetHeight * 2;
    const cx = w / 2, cy = h / 2;
    const radius = Math.min(w, h) * 0.35;
    const rad = (rotation * Math.PI) / 180;

    ctx.clearRect(0, 0, w, h);

    // Globe background
    const grd = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius);
    grd.addColorStop(0, 'rgba(0, 229, 255, 0.03)');
    grd.addColorStop(0.8, 'rgba(0, 229, 255, 0.01)');
    grd.addColorStop(1, 'transparent');
    ctx.fillStyle = grd;
    ctx.beginPath();
    ctx.arc(cx, cy, radius, 0, Math.PI * 2);
    ctx.fill();

    // Globe outline
    ctx.strokeStyle = 'rgba(0, 229, 255, 0.15)';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.arc(cx, cy, radius, 0, Math.PI * 2);
    ctx.stroke();

    // Grid lines (latitude)
    ctx.strokeStyle = 'rgba(0, 229, 255, 0.05)';
    ctx.lineWidth = 1;
    for (let lat = -60; lat <= 60; lat += 30) {
      const y = cy - (lat / 90) * radius;
      const rr = Math.sqrt(radius * radius - (cy - y) * (cy - y));
      if (rr > 0) {
        ctx.beginPath();
        ctx.ellipse(cx, y, rr, rr * 0.3, 0, 0, Math.PI * 2);
        ctx.stroke();
      }
    }

    // Grid lines (longitude)
    for (let lon = 0; lon < 180; lon += 30) {
      const angle = ((lon + rotation) * Math.PI) / 180;
      ctx.beginPath();
      ctx.ellipse(cx, cy, Math.abs(Math.cos(angle)) * radius, radius, 0, 0, Math.PI * 2);
      ctx.stroke();
    }

    // Plot points
    points.forEach((p) => {
      const lonRad = ((p.lon + rotation) * Math.PI) / 180;
      const latRad = (p.lat * Math.PI) / 180;
      const xProj = Math.cos(latRad) * Math.sin(lonRad);
      const yProj = Math.sin(latRad);
      const zProj = Math.cos(latRad) * Math.cos(lonRad);

      if (zProj > -0.1) {
        const screenX = cx + xProj * radius;
        const screenY = cy - yProj * radius;
        const alpha = Math.max(0.2, (zProj + 0.1) / 1.1);

        // Glow
        const glowGrd = ctx.createRadialGradient(screenX, screenY, 0, screenX, screenY, 12);
        glowGrd.addColorStop(0, `rgba(0, 229, 255, ${alpha * 0.6})`);
        glowGrd.addColorStop(1, 'transparent');
        ctx.fillStyle = glowGrd;
        ctx.beginPath();
        ctx.arc(screenX, screenY, 12, 0, Math.PI * 2);
        ctx.fill();

        // Dot
        ctx.fillStyle = `rgba(0, 229, 255, ${alpha})`;
        ctx.beginPath();
        ctx.arc(screenX, screenY, 3, 0, Math.PI * 2);
        ctx.fill();
      }
    });
  }, [rotation, points]);

  return (
    <div className="container-wide" style={{ paddingTop: 24, paddingBottom: 40 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <div>
          <h1 className="page-title" style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <GlobeIcon size={28} color="var(--cyan)" /> Device Map
          </h1>
          <p className="page-subtitle">{points.length} devices plotted globally</p>
        </div>
      </div>

      <div className="globe-container" style={{ position: 'relative' }}>
        {loading ? (
          <div className="loading-page"><div className="loading-spinner" /><p style={{ color: 'var(--text-muted)' }}>Loading map data...</p></div>
        ) : (
          <canvas ref={canvasRef} style={{ width: '100%', height: '100%', display: 'block' }} />
        )}

        {/* Stats overlay */}
        <div style={{ position: 'absolute', bottom: 16, left: 16, display: 'flex', gap: 8 }}>
          <div className="card-glass" style={{ padding: '8px 16px', borderRadius: 'var(--radius-md)', fontSize: '0.8rem' }}>
            <span style={{ color: 'var(--cyan)', fontWeight: 700 }}>{points.length}</span>
            <span style={{ color: 'var(--text-muted)', marginLeft: 6 }}>devices</span>
          </div>
        </div>

        {points.length === 0 && !loading && (
          <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div style={{ textAlign: 'center' }}>
              <GlobeIcon size={48} color="var(--text-muted)" style={{ opacity: 0.3 }} />
              <p style={{ color: 'var(--text-muted)', marginTop: 12 }}>No geo data available. Run some scans first!</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
