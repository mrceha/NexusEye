/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

export function formatNumber(n) {
  if (n >= 1000000) return (n / 1000000).toFixed(1) + 'M';
  if (n >= 1000) return (n / 1000).toFixed(1) + 'K';
  return String(n);
}

export function timeAgo(date) {
  if (!date) return 'N/A';
  const d = new Date(date);
  const now = new Date();
  const diff = Math.floor((now - d) / 1000);
  if (diff < 60) return `${diff}s ago`;
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return `${Math.floor(diff / 86400)}d ago`;
}

export function severityColor(severity) {
  const map = { critical: '#ef4444', high: '#f43f5e', medium: '#f59e0b', low: '#10b981' };
  return map[severity?.toLowerCase()] || '#8888a0';
}

export function countryFlag(code) {
  if (!code) return '🌐';
  return code.toUpperCase().replace(/./g, c => String.fromCodePoint(127397 + c.charCodeAt()));
}

export function statusColor(status) {
  const map = { completed: '#10b981', running: '#00e5ff', pending: '#f59e0b', failed: '#f43f5e', cancelled: '#8888a0' };
  return map[status] || '#8888a0';
}
