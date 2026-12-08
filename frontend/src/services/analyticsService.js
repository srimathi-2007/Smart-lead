import api from './api';

export const analyticsService = {
  async getOverview() {
    const { data } = await api.get('/analytics/overview');
    return data;
  },
  async getEngagement() {
    const { data } = await api.get('/analytics/engagement');
    return data;
  },
  async getModelEvaluation() {
    const { data } = await api.get('/analytics/model-evaluation');
    return data;
  },
  async listModelVersions() {
    const { data } = await api.get('/models');
    return data;
  },
  async retrainModel() {
    const { data } = await api.post('/models/retrain');
    return data;
  },
  async uploadDataset(file, autoTrain = true) {
    const formData = new FormData();
    formData.append('file', file);
    const { data } = await api.post(`/models/upload-dataset?auto_train=${autoTrain}`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
    return data;
  },
  async listReports() {
    const { data } = await api.get('/reports');
    return data;
  },
  async downloadCsv(leadCategory = '') {
    const params = leadCategory ? { lead_category: leadCategory } : {};
    const response = await api.get('/reports/export-csv', {
      params,
      responseType: 'blob',
    });
    return response.data;
  },
  async downloadAnalyticsJson() {
    const response = await api.get('/reports/analytics-json', { responseType: 'blob' });
    return response.data;
  },
  async downloadMetricsJson() {
    const response = await api.get('/reports/metrics-json', { responseType: 'blob' });
    return response.data;
  },
};
