/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { Filter, X } from 'lucide-react';
import { searchAPI } from '../utils/api';
import DeviceCard from '../components/DeviceCard';

export default function Results() {
  const [searchParams] = useSearchParams();
  const query = searchParams.get('q') || '';
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);

  useEffect(() => {
    if (!query) { setLoading(false); return; }
    setLoading(true);
    searchAPI.search({ q: query, page, per_page: 20 })
      .then((res) => setResults(res.data))
      .catch(() => setResults({ total: 0, results: [], aggregations: {} }))
      .finally(() => setLoading(false));
  }, [query, page]);

  if (loading) {
    return <div className="loading-page"><div className="loading-spinner" /><p style={{ color: 'var(--text-muted)' }}>Searching...</p></div>;
  }

  if (!query) {
    return (
      <div className="container" style={{ paddingTop: 60 }}>
        <div className="empty-state">
          <div className="empty-icon">🔍</div>
          <div className="empty-title">Enter a search query</div>
          <p style={{ color: 'var(--text-muted)', marginTop: 8 }}>Use the search bar to find devices</p>
        </div>
      </div>
    );
  }

  const aggs = results?.aggregations || {};

  return (
    <div className="container-wide" style={{ paddingTop: 24, paddingBottom: 60 }}>
      {/* Results header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <div>
          <h2 style={{ fontSize: '1.2rem', fontWeight: 700 }}>
            <span style={{ color: 'var(--cyan)', fontFamily: 'var(--font-mono)' }}>{results?.total || 0}</span> results for{' '}
            <span style={{ color: 'var(--text-secondary)' }}>"{query}"</span>
          </h2>
        </div>
      </div>

      <div className="page-with-sidebar">
        {/* Sidebar filters */}
        <aside className="sidebar">
          {aggs.top_ports?.length > 0 && (
            <div className="sidebar-section">
              <div className="sidebar-title">Top Ports</div>
              {aggs.top_ports.map((item) => (
                <div key={item.name} className="sidebar-item">
                  <span className="chip chip-port" style={{ fontSize: '0.75rem' }}>{item.name}</span>
                  <span className="sidebar-count">{item.count}</span>
                </div>
              ))}
            </div>
          )}
          {aggs.top_services?.length > 0 && (
            <div className="sidebar-section">
              <div className="sidebar-title">Services</div>
              {aggs.top_services.map((item) => (
                <div key={item.name} className="sidebar-item">
                  <span>{item.name}</span>
                  <span className="sidebar-count">{item.count}</span>
                </div>
              ))}
            </div>
          )}
          {aggs.top_countries?.length > 0 && (
            <div className="sidebar-section">
              <div className="sidebar-title">Countries</div>
              {aggs.top_countries.map((item) => (
                <div key={item.name} className="sidebar-item">
                  <span>{item.name}</span>
                  <span className="sidebar-count">{item.count}</span>
                </div>
              ))}
            </div>
          )}
          {aggs.top_products?.length > 0 && (
            <div className="sidebar-section">
              <div className="sidebar-title">Products</div>
              {aggs.top_products.map((item) => (
                <div key={item.name} className="sidebar-item">
                  <span>{item.name}</span>
                  <span className="sidebar-count">{item.count}</span>
                </div>
              ))}
            </div>
          )}
        </aside>

        {/* Results list */}
        <div>
          {results?.results?.length > 0 ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {results.results.map((device) => (
                <DeviceCard key={device.ip} device={device} />
              ))}
            </div>
          ) : (
            <div className="empty-state">
              <div className="empty-icon">📡</div>
              <div className="empty-title">No devices found</div>
              <p style={{ color: 'var(--text-muted)', marginTop: 8 }}>Try a different search query</p>
            </div>
          )}

          {/* Pagination */}
          {results?.pages > 1 && (
            <div style={{ display: 'flex', justifyContent: 'center', gap: 8, marginTop: 32 }}>
              <button className="btn btn-secondary btn-sm" disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</button>
              <span style={{ padding: '6px 16px', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                Page {page} of {results.pages}
              </span>
              <button className="btn btn-secondary btn-sm" disabled={page >= results.pages} onClick={() => setPage(page + 1)}>Next</button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
