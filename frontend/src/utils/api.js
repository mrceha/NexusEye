/* NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
 * Licensed under AGPL-3.0. See LICENSE and NOTICE files.
 * Attribution required — see NOTICE for terms. */

import axios from 'axios';

const API_BASE = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
});

// Attach token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('nexuseye_token');
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

// Auth
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
  regenerateKey: () => api.post('/auth/regenerate-key'),
};

// Search
export const searchAPI = {
  search: (params) => api.get('/search', { params }),
};

// Scans
export const scanAPI = {
  create: (data) => api.post('/scans', data),
  list: (params) => api.get('/scans', { params }),
  get: (id) => api.get(`/scans/${id}`),
  progress: (id) => api.get(`/scans/${id}/progress`),
  cancel: (id) => api.delete(`/scans/${id}`),
};

// Devices
export const deviceAPI = {
  get: (ip) => api.get(`/devices/${ip}`),
  list: (params) => api.get('/devices', { params }),
  history: (ip) => api.get(`/devices/${ip}/history`),
};

// Stats
export const statsAPI = {
  get: () => api.get('/stats'),
  geo: () => api.get('/stats/geo'),
};

export default api;
