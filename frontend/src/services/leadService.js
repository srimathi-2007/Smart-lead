import api from './api';

export const leadService = {
  async listLeads(params = {}) {
    const { data } = await api.get('/leads', { params });
    return data;
  },
  async getLeadDetail(id) {
    const { data } = await api.get(`/leads/${id}`);
    return data;
  },
  async createLead(payload) {
    const { data } = await api.post('/leads', payload);
    return data;
  },
  async updateLead(id, payload) {
    const { data } = await api.put(`/leads/${id}`, payload);
    return data;
  },
  async deleteLead(id) {
    await api.delete(`/leads/${id}`);
  },
  async addFollowUp(id, payload) {
    const { data } = await api.post(`/leads/${id}/follow-up`, payload);
    return data;
  },
  async scoreLead(payload) {
    const { data } = await api.post('/predictions/score', payload);
    return data;
  },
  async submitPublicEnquiry(payload) {
    const { data } = await api.post('/leads/public-enquiry', payload);
    return data;
  },
  async getPredictionHistory(leadId) {
    const { data } = await api.get(`/predictions/history/${leadId}`);
    return data;
  },
};
