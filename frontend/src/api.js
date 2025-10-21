import axios from "axios";

const API_BASE = "http://localhost:8000";

export const api = {
  deposit: (data) => axios.post(`${API_BASE}/deposit`, data),
  mint: (data) => axios.post(`${API_BASE}/mint`, data),
  redeem: (data) => axios.post(`${API_BASE}/redeem`, data),
  approve: (data) => axios.post(`${API_BASE}/redeem/approve`, data),
  listTransactions: () => axios.get(`${API_BASE}/transactions`),
  getRedeem: (id) => axios.get(`${API_BASE}/redeems/${id}`),
};
