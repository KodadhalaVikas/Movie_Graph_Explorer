import { useEffect, useState } from 'react'
import { api, ApiError } from '../api/client'
import ConnectionPath from './ConnectionPath'

const TABS = ['Overview', 'Similar titles', 'Trace a connection']

export default function MovieDetail({ movieId, allMovies, onSelectMovie }) {
  const [movie, setMovie] = useState(null)
  const [similar, setSimilar] = useState(null)
  const [tab, setTab] = useState('Overview')
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(true)

  const [targetId, setTargetId] = useState('')
  const [path, setPath] = useState(null)
  const [pathLoading, setPathLoading] = useState(false)
  const [pathError, setPathError] = useState(null)

  useEffect(() => {
    let cancelled = false
    setLoading(true)
    setError(null)
    setMovie(null)
    setSimilar(null)
    setPath(null)
    setTab('Overview')
    api.movieDetail(movieId)
      .then((m) => { if (!cancelled) setMovie(m) })
      .catch((e) => { if (!cancelled) setError(e instanceof ApiError ? e.message : 'Something went wrong.') })
      .finally(() => { if (!cancelled) setLoading(false) })
    return () => { cancelled = true }
  }, [movieId])

  useEffect(() => {
    if (tab !== 'Similar titles' || similar || !movie) return
    api.similarMovies(movieId).then(setSimilar).catch(() => setSimilar([]))
  }, [tab, movieId, similar, movie])

  function runTrace() {
    if (!targetId) return
    setPathLoading(true)
    setPathError(null)
    setPath(null)
    api.connectionPath(movieId, targetId)
      .then(setPath)
      .catch((e) => setPathError(e instanceof ApiError ? e.message : 'Could not trace a connection.'))
      .finally(() => setPathLoading(false))
  }

  if (loading) return <div className="panel-empty">Loading title…</div>
  if (error) return <div className="panel-error">{error}</div>
  if (!movie) return null

  return (
    <div className="movie-detail" style={{ '--accent': movie.color || '#C9A66B' }}>
      <div className="movie-detail-hero">
        <div className="hero-frame">{movie.title.charAt(0)}</div>
        <div>
          <p className="eyebrow">Feature · {movie.year}</p>
          <h2>{movie.title}</h2>
          <div className="chip-row">
            {movie.genres.map((g) => <span key={g} className="chip">{g}</span>)}
            {movie.rating != null && <span className="chip chip-gold">★ {movie.rating}</span>}
          </div>
        </div>
      </div>

      <p className="plot">{movie.plot}</p>

      <div className="tabs" role="tablist">
        {TABS.map((t) => (
          <button key={t} role="tab" aria-selected={tab === t} className={tab === t ? 'tab active' : 'tab'} onClick={() => setTab(t)}>
            {t}
          </button>
        ))}
      </div>

      {tab === 'Overview' && (
        <div className="tab-panel">
          <h4>Directed by</h4>
          <p className="mono-line">{movie.directors.join(', ') || 'Unknown'}</p>
          <h4>Cast</h4>
          <ul className="cast-list">
            {movie.cast.map((c) => (
              <li key={c.id}>
                <button className="link-btn" onClick={() => onSelectMovie(null, c.id)}>{c.name}</button>
                <span className="text-muted"> as {c.character}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {tab === 'Similar titles' && (
        <div className="tab-panel">
          <p className="query-note mono">
            2-hop traversal: Movie → shared actor → Movie, ranked by shared genres
          </p>
          {!similar && <div className="panel-empty small">Running graph query…</div>}
          {similar?.length === 0 && <div className="panel-empty small">No connected titles found in this dataset.</div>}
          <div className="similar-grid">
            {similar?.map((m) => (
              <button key={m.id} className="similar-item" style={{ '--card-color': m.color }} onClick={() => onSelectMovie(m.id)}>
                <div className="similar-swatch">{m.title.charAt(0)}</div>
                <div>
                  <strong>{m.title}</strong>
                  <p className="text-muted small">{m.year} · via {m.sharedActors.slice(0, 2).join(', ')}{m.sharedActors.length > 2 ? '…' : ''}</p>
                </div>
              </button>
            ))}
          </div>
        </div>
      )}

      {tab === 'Trace a connection' && (
        <div className="tab-panel">
          <p className="query-note mono">Variable-length shortestPath() query — up to 8 hops</p>
          <div className="trace-controls">
            <select value={targetId} onChange={(e) => setTargetId(e.target.value)}>
              <option value="">Choose a title to connect to…</option>
              {allMovies.filter((m) => m.id !== movieId).map((m) => (
                <option key={m.id} value={m.id}>{m.title} ({m.year})</option>
              ))}
            </select>
            <button className="btn-primary" disabled={!targetId || pathLoading} onClick={runTrace}>
              {pathLoading ? 'Tracing…' : 'Trace connection'}
            </button>
          </div>
          {pathError && <div className="panel-error small">{pathError}</div>}
          {path && <ConnectionPath path={path} />}
        </div>
      )}
    </div>
  )
}
