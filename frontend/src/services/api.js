import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Unauthorized - clear token and redirect to login
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  register: (data) => api.post('/api/auth/register', data),
  login: (data) => api.post('/api/auth/login', data),
};

// Resume API
export const resumeAPI = {
  upload: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/api/resume/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  getResume: (id) => api.get(`/api/resume/${id}`),
  listResumes: (skip = 0, limit = 10) => api.get(`/api/resume/?skip=${skip}&limit=${limit}`),
  deleteResume: (id) => api.delete(`/api/resume/${id}`),
  getQualityScore: (id) => api.get(`/api/resume/${id}/quality-score`),
};

// Analysis API
export const analysisAPI = {
  matchJob: (data) => api.post('/api/analyze/match', data),
  improveSectionimproveSection: (data) => api.post('/api/analyze/improve', data),
  checkATS: (resumeId) => api.post(`/api/analyze/ats-check?resume_id=${resumeId}`),
  getHistory: (skip = 0, limit = 20) => api.get(`/api/analyze/history?skip=${skip}&limit=${limit}`),
  getAnalysisDetail: (id) => api.get(`/api/analyze/history/${id}`),
};

// Jobs API
export const jobsAPI = {
  batchAnalyze: (data) => api.post('/api/jobs/batch-analyze', data),
  listJobs: (resumeId = null, skip = 0, limit = 50) => {
    const params = new URLSearchParams({ skip, limit });
    if (resumeId) params.append('resume_id', resumeId);
    return api.get(`/api/jobs/?${params}`);
  },
  exportCSV: (resumeId = null) => {
    const params = resumeId ? `?resume_id=${resumeId}` : '';
    return api.get(`/api/jobs/export/csv${params}`, { responseType: 'blob' });
  },
  deleteJob: (id) => api.delete(`/api/jobs/${id}`),
};

// User API
export const userAPI = {
  getProfile: () => api.get('/api/user/profile'),
  getAnalyticsDashboard: () => api.get('/api/user/analytics/dashboard'),
  getSkillsGap: () => api.get('/api/user/analytics/skills-gap'),
};

export default api;
