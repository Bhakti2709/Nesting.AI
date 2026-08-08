import axios from "axios";

const API_BASE_URL = process.env.REACT_APP_API_URL || "http://127.0.0.1:8000/api/v1";

export const machineService = {
  getMachines: () => axios.get(`${API_BASE_URL}/machines`),
};

export const materialService = {
  getMaterials: () => axios.get(`${API_BASE_URL}/materials`),
};

export const partService = {
  getParts: () => axios.get(`${API_BASE_URL}/parts`),
  importDXF: (file) => {
    const formData = new FormData();
    formData.append("file", file);
    return axios.post(`${API_BASE_URL}/parts/import`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
};

export const sheetService = {
  analyzeSheet: (file, widthMm, heightMm) => {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("known_width_mm", widthMm);
    formData.append("known_height_mm", heightMm);
    return axios.post(`${API_BASE_URL}/sheets/analyze`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  createSheet: (payload) => axios.post(`${API_BASE_URL}/sheets`, payload),
};

export const nestingService = {
  createJob: (payload) => axios.post(`${API_BASE_URL}/nesting/jobs`, payload),
  getJobs: () => axios.get(`${API_BASE_URL}/nesting/jobs`),
  getJobById: (id) => axios.get(`${API_BASE_URL}/nesting/jobs/${id}`),
  validateLayout: (payload) => axios.post(`${API_BASE_URL}/nesting/validate-layout`, payload),
};

export const analyticsService = {
  getSummary: () => axios.get(`${API_BASE_URL}/analytics/summary`),
};

export const exportService = {
  getDXFUrl: (jobId) => `${API_BASE_URL}/exports/${jobId}/dxf`,
  getPDFUrl: (jobId) => `${API_BASE_URL}/exports/${jobId}/pdf`,
  getGCodeUrl: (jobId) => `${API_BASE_URL}/exports/${jobId}/gcode`,
};
