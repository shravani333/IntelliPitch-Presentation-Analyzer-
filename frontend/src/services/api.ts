import axios from 'axios';
import type { User, AuthResponse, Analysis, AnalysisSummary } from '../types';

const api = axios.create({
  baseURL: 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const authAPI = {
  register: (data: { email: string; username: string; password: string; full_name?: string }) =>
    api.post<User>('/api/auth/register', data),
  
  login: (username: string, password: string) => {
    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    return api.post<AuthResponse>('/api/auth/login', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  
  getCurrentUser: () => api.get<User>('/api/auth/me'),
};

export const analysisAPI = {
  upload: (presentationName: string, pptFile: File, audioFile: File) => {
    const formData = new FormData();
    formData.append('presentation_name', presentationName);
    formData.append('ppt_file', pptFile);
    formData.append('audio_file', audioFile);
    
    return api.post<Analysis>('/api/analysis/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },
  
  getHistory: (skip = 0, limit = 20, includeArchived = false) =>
    api.get<AnalysisSummary[]>('/api/analysis/history', {
      params: { skip, limit, include_archived: includeArchived },
    }),
  
  getAnalysis: (id: number) =>
    api.get<Analysis>(`/api/analysis/${id}`),
  
  downloadReport: (id: number) =>
    api.get(`/api/analysis/${id}/report`, {
      responseType: 'blob',
    }),
  
  downloadTranscript: (id: number) =>
    api.get(`/api/analysis/${id}/transcript`, {
      responseType: 'blob',
    }),
  
  getTranscriptText: (id: number) =>
    api.get<{ 
      presentation_name: string; 
      transcript: string; 
      segments: Array<{start: number; end: number; text: string}>; 
      created_at: string 
    }>(`/api/analysis/${id}/transcript-text`),
  
  archive: (id: number) =>
    api.patch(`/api/analysis/${id}/archive`),
  
  delete: (id: number) =>
    api.delete(`/api/analysis/${id}`),
};

export default api;