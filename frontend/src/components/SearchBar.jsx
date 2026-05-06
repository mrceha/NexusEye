/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search } from 'lucide-react';

export default function SearchBar({ initialQuery = '', size = 'large' }) {
  const [query, setQuery] = useState(initialQuery);
  const navigate = useNavigate();

  const handleSubmit = (e) => {
    e.preventDefault();
    if (query.trim()) {
      navigate(`/search?q=${encodeURIComponent(query.trim())}`);
    }
  };

  const isLarge = size === 'large';

  return (
    <form onSubmit={handleSubmit} className="search-container" style={isLarge ? {} : { maxWidth: '480px' }}>
      <input
        type="text"
        className="search-input"
        placeholder="Search devices... (e.g. apache country:US port:443)"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        style={isLarge ? {} : { padding: '12px 48px 12px 16px', fontSize: '0.9rem' }}
      />
      <button type="submit" className="search-btn" style={isLarge ? {} : { width: '36px', height: '36px' }}>
        <Search size={isLarge ? 20 : 16} />
      </button>
    </form>
  );
}
