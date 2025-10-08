import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (email, password) => {
    const formData = new FormData();
    formData.append('username', email);
    formData.append('password', password);
    return api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  },
  getProfile: () => api.get('/auth/me'),
};

export const uploadAPI = {
  uploadAadhar: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/upload/aadhar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  },
  uploadPAN: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/upload/pan', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  },
  uploadBankStatements: (files) => {
    const formData = new FormData();
    files.forEach(file => {
      formData.append('files', file);
    });
    return api.post('/upload/bank-statements', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  },
  uploadCombinedBankStatement: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/upload/bank-statements', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
  },

  getMyDocuments: () => api.get('/upload/my-documents'),
};

export const predictionAPI = {
  predict: (data) => api.post('/predict/loan-eligibility', data),
  getMyApplications: () => api.get('/predict/my-applications'),
  getApplication: (id) => api.get(`/predict/application/${id}`),
};

export default api;