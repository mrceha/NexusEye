/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { Eye, EyeOff, ShieldAlert } from 'lucide-react';
import { authAPI } from '../utils/api';

export default function Login({ onAuth }) {
  const [isRegister, setIsRegister] = useState(false);
  const [form, setForm] = useState({ username: '', email: '', password: '' });
  const [showPw, setShowPw] = useState(false);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res = isRegister
        ? await authAPI.register(form)
        : await authAPI.login({ username: form.username, password: form.password });
      localStorage.setItem('nexuseye_token', res.data.access_token);
      onAuth(res.data.user);
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.detail || 'Authentication failed');
    } finally {
      setLoading(false);
    }
  };

  const easePremium = [0.16, 1, 0.3, 1];

  return (
    <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', position: 'relative', overflow: 'hidden', padding: '40px' }}>
      
      {/* Background Ambience */}
      <div className="ambient-light" style={{ opacity: 0.5 }} />
      <div style={{ position: 'absolute', top: '20%', right: '10%', width: 600, height: 600, background: 'radial-gradient(circle, rgba(139, 92, 246, 0.05) 0%, transparent 60%)', filter: 'blur(80px)', zIndex: 0 }} />
      <div style={{ position: 'absolute', bottom: '10%', left: '10%', width: 500, height: 500, background: 'radial-gradient(circle, rgba(0, 240, 255, 0.05) 0%, transparent 60%)', filter: 'blur(80px)', zIndex: 0 }} />

      <div style={{ width: '100%', maxWidth: 1200, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 80, alignItems: 'center', zIndex: 10 }}>
        
        {/* Left Side: Typography & Branding */}
        <motion.div
          initial={{ opacity: 0, x: -40 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 1.2, ease: easePremium }}
        >
          <div style={{ display: 'inline-flex', alignItems: 'center', gap: 12, marginBottom: 40 }}>
            <div className="logo-mark" style={{ width: 48, height: 48, fontSize: '1.5rem' }}>N</div>
            <span style={{ fontSize: '1.5rem', fontWeight: 700, letterSpacing: '-0.04em' }}>NexusEye</span>
          </div>

          <h1 style={{ fontSize: 'clamp(3rem, 5vw, 4.5rem)', fontWeight: 800, lineHeight: 1.1, letterSpacing: '-0.04em', marginBottom: 24 }}>
            Access the<br />
            <span className="text-gradient">Intelligence.</span>
          </h1>
          
          <p style={{ fontSize: '1.1rem', color: 'var(--text-secondary)', lineHeight: 1.6, maxWidth: 400 }}>
            Secure your perimeter. Discover shadows. NexusEye gives you absolute visibility over millions of connected endpoints.
          </p>

          <div style={{ marginTop: 60, display: 'flex', gap: 24 }}>
            <div style={{ width: 1, height: 60, background: 'linear-gradient(180deg, var(--text-primary), transparent)' }} />
            <div>
              <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.2em', color: 'var(--text-tertiary)', marginBottom: 8 }}>Authorized Access Only</div>
              <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)' }}>All activity is monitored and logged.</div>
            </div>
          </div>
        </motion.div>

        {/* Right Side: Glassmorphism Auth Panel */}
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1.2, delay: 0.2, ease: easePremium }}
        >
          <div className="glass-panel" style={{ padding: 48, borderRadius: 'var(--radius-xl)', position: 'relative' }}>
            
            <h2 style={{ fontSize: '2rem', fontWeight: 700, letterSpacing: '-0.04em', marginBottom: 8 }}>
              {isRegister ? 'Initialize Access' : 'Authenticate'}
            </h2>
            <p style={{ color: 'var(--text-secondary)', marginBottom: 40 }}>
              {isRegister ? 'Create your administrator profile.' : 'Enter your credentials to proceed.'}
            </p>

            {error && (
              <motion.div 
                initial={{ opacity: 0, scale: 0.95 }} 
                animate={{ opacity: 1, scale: 1 }}
                style={{ background: 'rgba(255, 42, 95, 0.05)', border: '1px solid rgba(255, 42, 95, 0.2)', borderRadius: 'var(--radius-md)', padding: '16px', marginBottom: 24, display: 'flex', alignItems: 'center', gap: 12, color: 'var(--pink)' }}
              >
                <ShieldAlert size={20} />
                <span style={{ fontSize: '0.9rem', fontWeight: 500 }}>{error}</span>
              </motion.div>
            )}

            <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
              
              <div>
                <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.1em' }}>Username</label>
                <input 
                  type="text" 
                  className="search-input" 
                  style={{ width: '100%', padding: '16px 24px', fontSize: '1rem' }}
                  placeholder="admin"
                  value={form.username} 
                  onChange={(e) => setForm({ ...form, username: e.target.value })} 
                  required 
                />
              </div>

              {isRegister && (
                <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }}>
                  <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.1em' }}>Email</label>
                  <input 
                    type="email" 
                    className="search-input" 
                    style={{ width: '100%', padding: '16px 24px', fontSize: '1rem' }}
                    placeholder="admin@nexuseye.io"
                    value={form.email} 
                    onChange={(e) => setForm({ ...form, email: e.target.value })} 
                    required 
                  />
                </motion.div>
              )}

              <div>
                <label style={{ display: 'block', fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-secondary)', marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.1em' }}>Password</label>
                <div style={{ position: 'relative' }}>
                  <input 
                    type={showPw ? 'text' : 'password'} 
                    className="search-input" 
                    style={{ width: '100%', padding: '16px 56px 16px 24px', fontSize: '1rem', letterSpacing: showPw ? 'normal' : '0.2em' }}
                    placeholder="••••••••"
                    value={form.password} 
                    onChange={(e) => setForm({ ...form, password: e.target.value })} 
                    required 
                    minLength={8} 
                  />
                  <button 
                    type="button" 
                    onClick={() => setShowPw(!showPw)} 
                    style={{ position: 'absolute', right: 20, top: '50%', transform: 'translateY(-50%)', background: 'none', border: 'none', color: 'var(--text-tertiary)', cursor: 'pointer', transition: 'color 0.3s' }}
                    onMouseOver={(e) => e.currentTarget.style.color = 'var(--text-primary)'}
                    onMouseOut={(e) => e.currentTarget.style.color = 'var(--text-tertiary)'}
                  >
                    {showPw ? <EyeOff size={20} /> : <Eye size={20} />}
                  </button>
                </div>
              </div>

              <button 
                type="submit" 
                className="btn btn-primary" 
                style={{ width: '100%', padding: '18px', marginTop: 12, fontSize: '1rem', fontWeight: 600 }} 
                disabled={loading}
              >
                {loading ? 'Processing...' : isRegister ? 'Initialize Account' : 'Secure Login'}
              </button>

            </form>

            <div style={{ marginTop: 40, textAlign: 'center', fontSize: '0.9rem', color: 'var(--text-tertiary)' }}>
              {isRegister ? 'Already authorized?' : "Need clearance?"}{' '}
              <span 
                onClick={() => { setIsRegister(!isRegister); setError(''); }} 
                style={{ color: 'var(--text-primary)', fontWeight: 600, cursor: 'pointer', borderBottom: '1px solid var(--text-primary)', paddingBottom: 2 }}
              >
                {isRegister ? 'Authenticate' : 'Request Access'}
              </span>
            </div>

          </div>
        </motion.div>

      </div>
    </div>
  );
}
