import { auth, firebaseConfigured } from './firebase';
const BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api';

async function request(path, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  if (firebaseConfigured && auth?.currentUser) headers.Authorization = `Bearer ${await auth.currentUser.getIdToken()}`;
  const response = await fetch(`${BASE}${path}`, { ...options, headers });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(body.error || `Request failed (${response.status})`);
  return body;
}
export const dashboard = () => request('/dashboard');
export const activities = () => request('/activities');
export const addActivity = data => request('/activities', { method: 'POST', body: JSON.stringify(data) });
export const removeActivity = id => request(`/activities/${encodeURIComponent(id)}`, { method: 'DELETE' });
export const updateBudget = monthly_budget_kg => request('/budget', { method: 'PUT', body: JSON.stringify({ monthly_budget_kg }) });
export const getRecommendations = () => request('/recommendations', { method: 'POST', body: JSON.stringify({}) });
export const exportUrl = `${BASE}/reports/export`;
export async function downloadReport() {
  const headers = {};
  if (firebaseConfigured && auth?.currentUser) headers.Authorization = `Bearer ${await auth.currentUser.getIdToken()}`;
  const response = await fetch(exportUrl, { headers });
  if (!response.ok) throw new Error('Could not download report');
  const blob = await response.blob(); const url = URL.createObjectURL(blob);
  const a = document.createElement('a'); a.href = url; a.download = 'ecotrack-report.csv'; a.click(); URL.revokeObjectURL(url);
}

export const askCoach = question => request('/coach', { method: 'POST', body: JSON.stringify({ question }) });

export const getTasks = () => request('/tasks');
export const createTask = title => request('/tasks', { method: 'POST', body: JSON.stringify({ title }) });
export const updateTask = (id, completed) => request(`/tasks/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify({ completed }) });
