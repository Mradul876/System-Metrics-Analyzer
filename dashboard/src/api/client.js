import axios from 'axios';

const BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
const TOKEN = process.env.REACT_APP_API_TOKEN || 'changeme-secret';

const client = axios.create({
  baseURL: BASE_URL,
  headers: {
    'X-API-Token': TOKEN,
    'Content-Type': 'application/json',
  },
});

export const getDevices = () => client.get('/api/devices').then((r) => r.data);

export const getDevice = (id) => client.get(`/api/devices/${id}`).then((r) => r.data);

export const getDeviceRecommendations = (id) =>
  client.get(`/api/devices/${id}/recommendations`).then((r) => r.data);

export default client;
