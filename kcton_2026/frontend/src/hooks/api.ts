import axios from 'axios';

const API_BASE_URL = '/api/v1';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Regions
export const getRegions = (search?: string, limit?: number) =>
  api.get('/regions', { params: { search, limit } });

export const getRegionDetail = (regionCode: string) =>
  api.get(`/regions/${regionCode}`);

// Municipalities
export const getMunicipalities = (params?: {
  region_code?: string;
  search?: string;
  mun_type?: string;
  limit?: number;
}) => api.get('/municipalities', { params });

export const getMunicipalityDetail = (munId: number) =>
  api.get(`/municipalities/${munId}`);

// Forecast
export const getForecast = (objectType: string, objectId: string, periods?: number) =>
  api.get(`/forecast/${objectType}/${objectId}`, { params: { periods } });

// Statistics
export const getStatisticsSummary = () =>
  api.get('/statistics/summary');

export const getTopGrowing = (limit?: number) =>
  api.get('/top/growing', { params: { limit } });

export const getTopDeclining = (limit?: number) =>
  api.get('/top/declining', { params: { limit } });
