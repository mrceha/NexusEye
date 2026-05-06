/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { useNavigate } from 'react-router-dom';
import { motion, useScroll, useTransform } from 'framer-motion';
import { Server, Shield, Globe, Terminal, Database, Camera } from 'lucide-react';
import SearchBar from '../components/SearchBar';

const STATS = [
  { label: 'Devices Indexed', value: '42.8M' },
  { label: 'Open Ports', value: '115M' },
  { label: 'Countries', value: '238' },
  { label: 'Vulnerabilities', value: '3.2M' }
];

export default function Home() {
  const navigate = useNavigate();
  const { scrollY } = useScroll();
  const y1 = useTransform(scrollY, [0, 1000], [0, 200]);
  const opacity1 = useTransform(scrollY, [0, 300], [1, 0]);

  const easePremium = [0.16, 1, 0.3, 1];

  const fadeUp = {
    hidden: { opacity: 0, y: 40 },
    visible: { opacity: 1, y: 0, transition: { duration: 1.2, ease: easePremium } }
  };

  const staggerContainer = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: { staggerChildren: 0.1, delayChildren: 0.2 }
    }
  };

  return (
    <div>
      {/* ── Hero Section (100vh) ───────────────────────────────── */}
      <section style={{ height: '100vh', display: 'flex', flexDirection: 'column', justifyContent: 'center', position: 'relative', overflow: 'hidden' }}>
        <div className="ambient-light" />
        
        <motion.div 
          style={{ y: y1, opacity: opacity1, textAlign: 'center', zIndex: 10, padding: '0 40px' }}
          initial="hidden"
          animate="visible"
          variants={staggerContainer}
        >
          <motion.div variants={fadeUp} style={{ marginBottom: 24 }}>
            <span style={{ fontSize: '0.85rem', fontWeight: 600, letterSpacing: '0.2em', color: 'var(--text-secondary)', textTransform: 'uppercase' }}>
              Designed & Engineered by mrceha
            </span>
          </motion.div>

          <motion.h1 
            variants={fadeUp} 
            style={{ 
              fontSize: 'clamp(4rem, 8vw, 10rem)', 
              fontWeight: 800, 
              lineHeight: 0.9, 
              letterSpacing: '-0.06em',
              marginBottom: 40
            }}
          >
            See Every Device.
            <br />
            <span className="text-gradient">Anywhere.</span>
          </motion.h1>

          <motion.div variants={fadeUp} style={{ display: 'flex', justifyContent: 'center', marginBottom: 40 }}>
            <SearchBar size="large" />
          </motion.div>

          <motion.div variants={fadeUp} style={{ display: 'flex', justifyContent: 'center', gap: 12, flexWrap: 'wrap' }}>
            {['apache', 'port:22', 'country:DE', 'has_vuln:true'].map((q) => (
              <motion.button 
                key={q}
                whileHover={{ scale: 1.05, backgroundColor: 'rgba(255,255,255,0.05)' }}
                whileTap={{ scale: 0.95 }}
                className="chip"
                onClick={() => navigate(`/search?q=${encodeURIComponent(q)}`)}
                style={{ cursor: 'pointer' }}
              >
                {q}
              </motion.button>
            ))}
          </motion.div>
        </motion.div>

        {/* Scroll Indicator */}
        <motion.div 
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 1.5, duration: 1 }}
          style={{ position: 'absolute', bottom: 40, left: '50%', transform: 'translateX(-50%)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 12, color: 'var(--text-tertiary)' }}
        >
          <span style={{ fontSize: '0.7rem', textTransform: 'uppercase', letterSpacing: '0.2em' }}>Scroll</span>
          <div style={{ width: 1, height: 40, background: 'linear-gradient(180deg, var(--text-tertiary) 0%, transparent 100%)' }} />
        </motion.div>
      </section>

      {/* ── Stats Section ──────────────────────────────────────── */}
      <section className="container-wide" style={{ padding: '120px 40px' }}>
        <motion.div 
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, margin: "-100px" }}
          variants={staggerContainer}
          className="grid-4"
        >
          {STATS.map((s) => (
            <motion.div key={s.label} variants={fadeUp} style={{ padding: '0 24px', borderLeft: '1px solid var(--border-ultra-thin)' }}>
              <div className="stat-value">{s.value}</div>
              <div className="stat-label">{s.label}</div>
            </motion.div>
          ))}
        </motion.div>
      </section>

      {/* ── Deep Analytics / Editorial Feature ─────────────────── */}
      <section className="container" style={{ padding: '120px 40px' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 80, alignItems: 'center' }}>
          <motion.div
            initial={{ opacity: 0, x: -40 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 1.2, ease: easePremium }}
          >
            <h2 style={{ fontSize: '3.5rem', fontWeight: 700, letterSpacing: '-0.04em', lineHeight: 1.1, marginBottom: 24 }}>
              Unprecedented visibility.<br/>
              <span className="text-gradient">Zero compromise.</span>
            </h2>
            <p style={{ fontSize: '1.1rem', color: 'var(--text-secondary)', lineHeight: 1.8, marginBottom: 40 }}>
              NexusEye redefines network intelligence. Powered by an asynchronous scanning engine and Elasticsearch, it processes millions of banners, detects services, and matches CVEs in real-time. Built entirely by mrceha.
            </p>
            <button className="btn btn-secondary" onClick={() => navigate('/scans')}>Launch a Scan</button>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 1.5, ease: easePremium }}
            className="glass-panel"
            style={{ height: 500, borderRadius: 'var(--radius-xl)', position: 'relative', overflow: 'hidden', display: 'flex', alignItems: 'center', justifyContent: 'center' }}
          >
            {/* Abstract visualizer inside the glass panel */}
            <div style={{ width: 300, height: 300, border: '1px solid var(--border-focus)', borderRadius: '50%', position: 'absolute', animation: 'spin 20s linear infinite' }} />
            <div style={{ width: 200, height: 200, border: '1px dashed rgba(255,255,255,0.2)', borderRadius: '50%', position: 'absolute', animation: 'spin 15s linear infinite reverse' }} />
            <div style={{ fontSize: '1.5rem', fontWeight: 300, letterSpacing: '0.5em', color: 'var(--text-tertiary)' }}>NEXUSEYE</div>
          </motion.div>
        </div>
      </section>

      {/* ── Footer ─────────────────────────────────────────────── */}
      <footer style={{ padding: '80px 40px', borderTop: '1px solid var(--border-ultra-thin)', marginTop: 80 }}>
        <div className="container-wide" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ fontSize: '1.25rem', fontWeight: 600, letterSpacing: '-0.04em' }}>NexusEye</div>
          <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
            © {new Date().getFullYear()} — Designed & Engineered by <a href="https://github.com/mrceha" style={{ color: 'var(--text-primary)' }}>mrceha</a>
          </div>
        </div>
      </footer>
    </div>
  );
}
