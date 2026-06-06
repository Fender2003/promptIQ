import axios, { AxiosInstance } from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api'

interface AuthToken {
  access_token: string
  token_type: string
}

class APIClient {
  private client: AxiosInstance
  private token: string | null = null

  constructor() {
    this.client = axios.create({
      baseURL: API_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    })

    // Load token from localStorage if available
    if (typeof window !== 'undefined') {
      this.token = localStorage.getItem('access_token')
      this.updateAuthHeader()
    }

    // Add request interceptor to include token
    this.client.interceptors.request.use((config) => {
      if (this.token) {
        config.headers.Authorization = `Bearer ${this.token}`
      }
      return config
    })
  }

  setToken(token: string) {
    this.token = token
    if (typeof window !== 'undefined') {
      localStorage.setItem('access_token', token)
    }
    this.updateAuthHeader()
  }

  private updateAuthHeader() {
    if (this.token) {
      this.client.defaults.headers.common['Authorization'] = `Bearer ${this.token}`
    }
  }

  clearToken() {
    this.token = null
    if (typeof window !== 'undefined') {
      localStorage.removeItem('access_token')
    }
    delete this.client.defaults.headers.common['Authorization']
  }

  // Auth endpoints
  async register(email: string, name: string, password: string) {
    const response = await this.client.post('/auth/register', {
      email,
      name,
      password,
    })
    if (response.data.access_token) {
      this.setToken(response.data.access_token)
    }
    return response.data
  }

  async login(email: string, password: string) {
    const response = await this.client.post('/auth/login', {
      email,
      password,
    })
    if (response.data.access_token) {
      this.setToken(response.data.access_token)
    }
    return response.data
  }

  async getCurrentUser() {
    return this.client.get('/auth/me')
  }

  // Project endpoints
  async getProjects() {
    return this.client.get('/projects')
  }

  async createProject(role: string, project_description: string) {
    return this.client.post('/projects', { role, project_description })
  }

  async getProject(projectId: string) {
    return this.client.get(`/projects/${projectId}`)
  }

  // Session endpoints
  async getSessions(projectId: string) {
    return this.client.get(`/sessions/${projectId}`)
  }

  async createSession(projectId: string) {
    return this.client.post('/sessions', { project_id: projectId })
  }

  async getSession(sessionId: string) {
    return this.client.get(`/sessions/${sessionId}`)
  }

  async endSession(sessionId: string) {
    return this.client.put(`/sessions/${sessionId}`, {})
  }

  // Message endpoints
  async getMessages(sessionId: string) {
    return this.client.get(`/messages/${sessionId}`)
  }

  async sendMessage(sessionId: string, content: string) {
    return this.client.post(`/messages/${sessionId}`, { content })
  }

  // Score endpoints
  async getSessionScores(sessionId: string) {
    return this.client.get(`/scores/session/${sessionId}`)
  }

  async getDashboardOverview() {
    return this.client.get('/scores/dashboard/overview')
  }
}

export const apiClient = new APIClient()
