import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor to handle auth errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  signup: (userData: any) => api.post('/auth/signup', userData),
  login: (credentials: any) => api.post('/auth/login-json', credentials),
  getCurrentUser: () => api.get('/auth/me'),
  logout: () => api.post('/auth/logout'),
};

// Leagues API
export const leaguesAPI = {
  getLeagues: () => api.get('/leagues'),
  getLeague: (id: string) => api.get(`/leagues/${id}`),
  createLeague: (leagueData: any) => api.post('/leagues', leagueData),
  updateLeague: (id: string, leagueData: any) => api.put(`/leagues/${id}`, leagueData),
  getDivisions: (leagueId: string) => api.get(`/leagues/${leagueId}/divisions`),
  createDivision: (leagueId: string, divisionData: any) => 
    api.post(`/leagues/${leagueId}/divisions`, divisionData),
  joinLeague: (leagueId: string) => api.post(`/leagues/${leagueId}/join`),
};

// Matches API
export const matchesAPI = {
  requestMatch: (matchData: any) => api.post('/matches/request', matchData),
  respondToMatch: (matchId: string, response: any) => 
    api.post(`/matches/${matchId}/respond`, response),
  updateMatch: (matchId: string, updateData: any) => 
    api.put(`/matches/${matchId}`, updateData),
  cancelMatch: (matchId: string, cancelData: any) => 
    api.post(`/matches/${matchId}/cancel`, cancelData),
  getUserMatches: () => api.get('/matches/user/matches'),
  getDivisionMatches: (divisionId: string) => api.get(`/matches/divisions/${divisionId}/matches`),
  submitScore: (matchId: string, scoreData: any) => 
    api.post(`/matches/${matchId}/score`, scoreData),
  createDispute: (matchId: string, disputeData: any) => 
    api.post(`/matches/${matchId}/dispute`, disputeData),
};

// Rankings API
export const rankingsAPI = {
  getDivisionRankings: (divisionId: string) => api.get(`/rankings/divisions/${divisionId}`),
  getUserStats: () => api.get('/rankings/user/stats'),
  getPlayerStats: (userId: string) => api.get(`/rankings/user/${userId}/stats`),
};

// Payments API
export const paymentsAPI = {
  createPaymentSession: (paymentData: any) => api.post('/payments/session', paymentData),
  getPaymentStatus: (sessionId: string) => api.get(`/payments/status/${sessionId}`),
  getUserPayments: () => api.get('/payments/user/payments'),
};

// Courts API
export const courtsAPI = {
  getCourts: (params?: any) => api.get('/courts', { params }),
  getCourt: (id: string) => api.get(`/courts/${id}`),
  createCourt: (courtData: any) => api.post('/courts', courtData),
  searchNearbyCourts: (params: any) => api.get('/courts/search/nearby', { params }),
};

// Users API
export const usersAPI = {
  getCurrentUser: () => api.get('/users/me'),
  updateCurrentUser: (userData: any) => api.put('/users/me', userData),
  uploadProfilePicture: (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/users/me/profile-picture', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },
  getUserProfile: (userId: string) => api.get(`/users/${userId}`),
};

export default api;
