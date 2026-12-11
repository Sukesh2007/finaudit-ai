import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000',
  withCredentials: true,
})

const csrfHeaderName = 'X-CSRF-Token'
let csrfToken: string | null = null
let csrfRequest: Promise<string> | null = null

export function updateCsrfToken(token: string | null) {
  csrfToken = token
}

export async function ensureCsrfToken(): Promise<string> {
  if (csrfToken) return csrfToken
  if (!csrfRequest) {
    csrfRequest = api
      .get<{ csrf_token: string }>('/auth/csrf')
      .then(({ data }) => {
        csrfToken = data.csrf_token
        return data.csrf_token
      })
      .finally(() => {
        csrfRequest = null
      })
  }
  return csrfRequest
}

api.interceptors.request.use(async (config) => {
  const method = config.method?.toUpperCase()
  if (method && !['GET', 'HEAD', 'OPTIONS'].includes(method)) {
    const token = await ensureCsrfToken()
    config.headers.set(csrfHeaderName, token)
  }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error: unknown) => Promise.reject(error),
)

export default api
