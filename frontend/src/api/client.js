const BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status
  }
}

async function request(path) {
  let res
  try {
    res = await fetch(`${BASE_URL}${path}`)
  } catch (networkErr) {
    throw new ApiError(
      'Cannot reach the API server. Is the backend running?',
      0
    )
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`
    try {
      const body = await res.json()
      if (body?.detail) detail = body.detail
    } catch {
      // ignore body parse failure
    }
    throw new ApiError(detail, res.status)
  }
  return res.json()
}

export const api = {
  health: () => request('/api/health'),
  stats: () => request('/api/stats'),
  genres: () => request('/api/genres'),
  listMovies: (q) => request(`/api/movies${q ? `?q=${encodeURIComponent(q)}` : ''}`),
  movieDetail: (id) => request(`/api/movies/${id}`),
  similarMovies: (id) => request(`/api/movies/${id}/similar`),
  connectionPath: (sourceId, targetId) => request(`/api/movies/${sourceId}/path/${targetId}`),
}

export { ApiError }
