/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { useState, useEffect } from 'react';
import { BrowserRouter, Routes, Route, Navigate, useLocation } from 'react-router-dom';
import { AnimatePresence, motion } from 'framer-motion';
import Navbar from './components/Navbar';
import Home from './pages/Home';
import Login from './pages/Login';
import Results from './pages/Results';
import DeviceDetail from './pages/DeviceDetail';
import Dashboard from './pages/Dashboard';
import Scans from './pages/Scans';
import Maps from './pages/Maps';
import Explore from './pages/Explore';
import { authAPI } from './utils/api';

function ProtectedRoute({ user, children }) {
  if (!user) return <Navigate to="/login" replace />;
  return children;
}

// Wrapper for page transitions
const PageWrapper = ({ children }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.3, ease: "easeOut" }}
    >
      {children}
    </motion.div>
  );
};

const AnimatedRoutes = ({ user, setUser }) => {
  const location = useLocation();
  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        <Route path="/" element={<PageWrapper><Home /></PageWrapper>} />
        <Route path="/login" element={<PageWrapper><Login onAuth={setUser} /></PageWrapper>} />
        <Route path="/search" element={<ProtectedRoute user={user}><PageWrapper><Results /></PageWrapper></ProtectedRoute>} />
        <Route path="/device/:ip" element={<ProtectedRoute user={user}><PageWrapper><DeviceDetail /></PageWrapper></ProtectedRoute>} />
        <Route path="/dashboard" element={<ProtectedRoute user={user}><PageWrapper><Dashboard /></PageWrapper></ProtectedRoute>} />
        <Route path="/scans" element={<ProtectedRoute user={user}><PageWrapper><Scans /></PageWrapper></ProtectedRoute>} />
        <Route path="/maps" element={<ProtectedRoute user={user}><PageWrapper><Maps /></PageWrapper></ProtectedRoute>} />
        <Route path="/explore" element={<ProtectedRoute user={user}><PageWrapper><Explore /></PageWrapper></ProtectedRoute>} />
      </Routes>
    </AnimatePresence>
  );
};

export default function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem('nexuseye_token');
    if (token) {
      authAPI.me()
        .then((res) => setUser(res.data))
        .catch(() => localStorage.removeItem('nexuseye_token'))
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('nexuseye_token');
    setUser(null);
  };

  if (loading) {
    return (
      <div style={{ minHeight: '100vh', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'var(--bg-deep)' }}>
        <div className="loading-spinner" />
      </div>
    );
  }

  return (
    <BrowserRouter>
      <div className="app-layout">
        <Navbar user={user} onLogout={handleLogout} />
        <main className="app-content">
          <AnimatedRoutes user={user} setUser={setUser} />
        </main>
        <div className="mrceha-watermark">Developed by mrceha</div>
      </div>
    </BrowserRouter>
  );
}
