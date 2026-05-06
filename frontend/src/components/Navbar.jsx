/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { Link, useLocation, useNavigate } from 'react-router-dom';
import { Search, Globe, BarChart3, Radar, Compass, LogOut, User } from 'lucide-react';
import { motion } from 'framer-motion';
import SearchBar from './SearchBar';

export default function Navbar({ user, onLogout }) {
  const location = useLocation();
  const isHome = location.pathname === '/';
  const isActive = (path) => location.pathname === path ? 'navbar-link active' : 'navbar-link';

  return (
    <motion.nav 
      initial={{ y: -100 }}
      animate={{ y: 0 }}
      transition={{ type: 'spring', stiffness: 100, damping: 20 }}
      className="navbar"
    >
      <div className="navbar-inner">
        <Link to="/" className="navbar-brand" style={{ textDecoration: 'none' }}>
          <motion.div 
            whileHover={{ scale: 1.1, rotate: 5 }}
            whileTap={{ scale: 0.95 }}
            className="logo-icon"
          >
            N
          </motion.div>
          <span>NexusEye</span>
          <span className="mrceha-credit">by mrceha</span>
        </Link>

        {!isHome && (
          <motion.div 
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            style={{ flex: 1, display: 'flex', justifyContent: 'center', padding: '0 24px' }}
          >
            <SearchBar size="small" initialQuery="" />
          </motion.div>
        )}

        <div className="navbar-links">
          {[
            { path: '/search', icon: <Search size={16} />, label: 'Search' },
            { path: '/maps', icon: <Globe size={16} />, label: 'Maps' },
            { path: '/dashboard', icon: <BarChart3 size={16} />, label: 'Dashboard' },
            { path: '/scans', icon: <Radar size={16} />, label: 'Scans' },
            { path: '/explore', icon: <Compass size={16} />, label: 'Explore' }
          ].map((item) => (
            <Link key={item.path} to={item.path} className={isActive(item.path)}>
              {item.icon} {item.label}
            </Link>
          ))}
        </div>

        <div className="navbar-actions">
          {user ? (
            <>
              <span style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                <User size={14} style={{ marginRight: 4, verticalAlign: 'middle' }} />
                {user.username}
              </span>
              <button className="btn btn-ghost btn-sm" onClick={onLogout}><LogOut size={14} /></button>
            </>
          ) : (
            <Link to="/login" className="btn btn-primary btn-sm">Sign In</Link>
          )}
        </div>
      </div>
    </motion.nav>
  );
}
