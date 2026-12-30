import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_URL,
  headers: { "Content-Type": "application/json" },
});

// Request interceptor - add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("beacon-auth");
    if (token) {
      try {
        const authData = JSON.parse(token);
        if (authData?.state?.token) {
          config.headers.Authorization = `Bearer ${authData.state.token}`;
        }
      } catch (error) {
        console.error("Error parsing auth token:", error);
      }
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor - handle 401 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    // if (error.response?.status === 401) {
    //   localStorage.removeItem("beacon-auth");
    //   window.location.href = "/login";
    // }
    if (
      error.response?.status === 401 &&
      !error.config.url.includes("/auth/login")
    ) {
      localStorage.removeItem("beacon-auth");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

// ============ AUTH ENDPOINTS ============
export const authAPI = {
  login: (credentials) => api.post("/auth/login", credentials),
  register: (userData) => api.post("/auth/register", userData),
  me: () => api.get("/auth/me"),
  logout: () => api.post("/auth/logout"),
  updateProfile: (data) => api.put("/auth/profile", data),
  verifyEmail: (token) => api.get(`/auth/verify-email/${token}`),
  resendVerification: (email) =>
    api.post("/auth/resend-verification", null, { params: { email } }),
};

// ============ USER ENDPOINTS ============
export const userAPI = {
  listUsers: (params) => api.get("/users/list", { params }),
  getPendingUsers: () => api.get("/users/pending"),
  approveUser: (userId, notes = null) =>
    api.post(`/users/approve/${userId}`, { notes }),
  rejectUser: (userId, notes = null) =>
    api.post(`/users/reject/${userId}`, { notes }),
  revokeApproval: (userId, notes = null) =>
    api.post(`/users/revoke/${userId}`, { notes }),
  deleteUser: (userId) => api.delete(`/users/delete/${userId}`),
  changeRole: (userId, newRole, notes) =>
    api.patch(`/users/change-role/${userId}`, { new_role: newRole, notes }),
};

// ============ INSTITUTION ENDPOINTS ============
export const institutionAPI = {
  list: (type) => api.get("/institutions/list", { params: { type } }), // Authenticated - filtered by role
  listPublic: (type) => api.get("/institutions/public", { params: { type } }), // Public - for registration
  create: (data) => api.post("/institutions/create", data),
  delete: (institutionId, data) =>
    api.delete(`/institutions/${institutionId}`, { data }),
  assignUser: (userId, institutionId) =>
    api.patch(`/institutions/assign-user/${userId}`, {
      institution_id: institutionId,
    }),
  getUsers: (institutionId) => api.get(`/institutions/${institutionId}/users`),
};

// ============ DOCUMENT ENDPOINTS ============
export const documentAPI = {
  listDocuments: (params) => api.get("/documents/list", { params }),
  getDocument: (docId) => api.get(`/documents/${docId}`),
  uploadDocument: (formData) =>
    api.post("/documents/upload", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),
  updateMetadata: (docId, metadata) =>
    api.patch(`/documents/${docId}/metadata`, metadata),
  deleteDocument: (docId) => api.delete(`/documents/${docId}`),
  downloadDocument: (docId) =>
    api.get(`/documents/${docId}/download`, { responseType: "blob" }),
  reprocessEmbeddings: () => api.post("/documents/reprocess-embeddings"),
  getVectorStats: () => api.get("/documents/vector-stats"),
  getStorageHealth: () => api.get("/storage/health"),

  // Workflow endpoints
  submitForReview: (docId) => api.post(`/documents/${docId}/submit-for-review`),
  approveDocument: (docId) => api.post(`/documents/${docId}/approve`),
  rejectDocument: (docId, reason) =>
    api.post(`/documents/${docId}/reject`, { reason }),
  requestChanges: (docId, changes) =>
    api.post(`/documents/${docId}/request-changes`, {
      changes_requested: changes,
    }),
  getPendingApprovals: () => api.get("/documents/approvals/pending"),
  updateStatus: (docId, newStatus) =>
    api.post(`/documents/${docId}/update-status`, { new_status: newStatus }),
};

// ============ APPROVAL ENDPOINTS ============
export const approvalAPI = {
  getPendingDocuments: () => api.get("/approvals/documents/pending"),
  getApprovedDocuments: () => api.get("/approvals/documents/approved"),
  getRejectedDocuments: () => api.get("/approvals/documents/rejected"),
  approveDocument: (docId, notes) =>
    api.post(`/approvals/documents/approve/${docId}`, { notes }),
  rejectDocument: (docId, notes) =>
    api.post(`/approvals/documents/reject/${docId}`, { notes }),
  getDocumentHistory: (docId) =>
    api.get(`/approvals/documents/history/${docId}`),
};

// ============ BOOKMARK ENDPOINTS (NEW) ============
export const bookmarkAPI = {
  toggle: (docId) => api.post(`/bookmark/toggle/${docId}`),
  list: () => api.get("/bookmark/list"),
};

// ============ NOTIFICATION ENDPOINTS ============
export const notificationAPI = {
  list: (params) => api.get("/notifications/list", { params }),
  grouped: () => api.get("/notifications/grouped"),
  unreadCount: () => api.get("/notifications/unread-count"),
  markRead: (id) => api.post(`/notifications/${id}/mark-read`),
  markAllRead: () => api.post("/notifications/mark-all-read"),
  delete: (id) => api.delete(`/notifications/${id}`),
  clearAll: () => api.delete("/notifications/clear-all"),
};

// ============ AUDIT ENDPOINTS ============
export const auditAPI = {
  getLogs: (params) => api.get("/audit/logs", { params }),
  getActionTypes: () => api.get("/audit/actions"),
  getUserActivity: (userId, days) =>
    api.get(`/audit/user/${userId}/activity`, { params: { days } }),
  getSummary: (days) => api.get("/audit/summary", { params: { days } }),
};

// ============ CHAT ENDPOINTS ============
export const chatAPI = {
  // Chat query (modified to include session_id)
  query: (question, sessionId = null) =>
    api.post("/chat/query", {
      question,
      session_id: sessionId,
    }),

  // Chat history management
  createSession: (title = null) => api.post("/chat/sessions", { title }),

  listSessions: (params = {}) => api.get("/chat/sessions", { params }),

  getSessionMessages: (sessionId) =>
    api.get(`/chat/sessions/${sessionId}/messages`),

  updateSessionTitle: (sessionId, title) =>
    api.put(`/chat/sessions/${sessionId}`, { title }),

  deleteSession: (sessionId) => api.delete(`/chat/sessions/${sessionId}`),

  searchSessions: (query, limit = 20) =>
    api.get("/chat/sessions/search", {
      params: { q: query, limit },
    }),
};

// ============ VOICE ENDPOINTS ============
export const voiceAPI = {
  transcribe: (audioFile, language = null) => {
    const formData = new FormData();
    formData.append("audio", audioFile);
    if (language) formData.append("language", language);
    return api.post("/voice/transcribe", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  query: (audioFile, language = null, threadId = null) => {
    const formData = new FormData();
    formData.append("audio", audioFile);
    if (language) formData.append("language", language);
    if (threadId) formData.append("thread_id", threadId);
    return api.post("/voice/query", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  queryStream: (audioFile, language = null, threadId = null) => {
    const formData = new FormData();
    formData.append("audio", audioFile);
    if (language) formData.append("language", language);
    if (threadId) formData.append("thread_id", threadId);
    return `${API_URL}/voice/query/stream`;
  },
  engineInfo: () => api.get("/voice/engine-info"),
  health: () => api.get("/voice/health"),
};

// ============ SYSTEM ENDPOINTS ============
export const systemAPI = {
  health: () => api.get("/health"),
  root: () => api.get("/"),
};

export default api;

// ============ NOTES ENDPOINTS ============
export const notesAPI = {
  // Create a new note
  create: (noteData) => api.post("/api/notes/", noteData),

  // Get all notes (optionally filtered by document_id or search)
  list: (params) => api.get("/api/notes/", { params }),

  // Get a specific note
  get: (noteId) => api.get(`/api/notes/${noteId}`),

  // Update a note
  update: (noteId, noteData) => api.put(`/api/notes/${noteId}`, noteData),

  // Delete a note
  delete: (noteId) => api.delete(`/api/notes/${noteId}`),

  // Get notes statistics
  stats: () => api.get("/api/notes/stats/summary"),
};

// ============ DATA SOURCE ENDPOINTS ============
export const dataSourceAPI = {
  // Request new data source connection
  request: (data) => api.post("/data-sources/request", data),

  // Get user's own requests
  myRequests: () => api.get("/data-sources/my-requests"),

  // Get pending requests (Developer only)
  pendingRequests: () => api.get("/data-sources/requests/pending"),

  // Approve request (Developer only)
  approve: (id) => api.post(`/data-sources/requests/${id}/approve`),

  // Reject request (Developer only)
  reject: (id, reason) =>
    api.post(`/data-sources/requests/${id}/reject`, {
      rejection_reason: reason,
    }),

  // Test database connection
  testConnection: (data) => api.post("/data-sources/test-connection", data),

  // List all data sources (Developer only)
  list: (params) => api.get("/data-sources/list", { params }),

  // Get specific data source
  get: (id) => api.get(`/data-sources/${id}`),

  // Trigger manual sync
  triggerSync: (id, params) =>
    api.post(`/data-sources/${id}/sync`, null, { params }),

  // Get sync logs
  syncLogs: (id, limit = 10) =>
    api.get(`/data-sources/${id}/sync-logs`, { params: { limit } }),

  // Get active sources (Developer only)
  activeSources: () => api.get("/data-sources/active"),

  // Get all sync logs
  allSyncLogs: (limit = 50) =>
    api.get("/data-sources/sync-logs/all", { params: { limit } }),
};
