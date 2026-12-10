import axios from 'axios';

// Default to local backend if not specified
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const fetchOverview = async () => {
  const { data } = await apiClient.get('/dashboard/overview');
  return data;
};

export const fetchManeuverAnalysis = async (payload: any) => {
  const { data } = await apiClient.post('/maneuvers/analyze', payload);
  return data;
};

export const approveManeuver = async (payload: any) => {
  const { data } = await apiClient.post('/dashboard/approve-maneuver', payload);
  return data;
};

export const fetchDataSourceStatus = async () => {
  const { data } = await apiClient.get('/data-source/status');
  return data;
};

export const refreshDataSource = async () => {
  const { data } = await apiClient.post('/data-source/refresh');
  return data;
};

export const createAssessment = async () => {
  const { data } = await apiClient.post('/assessments/');
  return data;
};

export const fetchAssessments = async () => {
  const { data } = await apiClient.get('/assessments/');
  return data;
};

export const fetchAssessmentById = async (id: string) => {
  const { data } = await apiClient.get(`/assessments/${id}`);
  return data;
};

export const approveAssessmentManeuver = async (id: string, maneuverId: string) => {
  const { data } = await apiClient.post(`/assessments/${id}/approve`, { maneuver_id: maneuverId });
  return data;
};

export const rejectAssessment = async (id: string) => {
  const { data } = await apiClient.post(`/assessments/${id}/reject`);
  return data;
};

export const fetchSystemValidation = async () => {
  const { data } = await apiClient.get('/system/validation');
  return data;
};

export const fetchSystemHealth = async () => {
  const { data } = await apiClient.get('/system/health');
  return data;
};

export const resetAssessments = async () => {
  const { data } = await apiClient.post('/assessments/reset');
  return data;
};

export const fetchCatalogState = async () => {
  const { data } = await apiClient.get('/orbits/catalog-state');
  return data;
};

export const fetchAssessmentVisualization = async (id: string) => {
  const { data } = await apiClient.get(`/assessments/${id}/visualization`);
  return data;
};
