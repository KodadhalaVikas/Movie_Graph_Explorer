import { useEffect, useState } from 'react'
import { api, ApiError } from './api/client'
import SearchBar from './components/SearchBar'
import MovieCard from './components/MovieCard'
import MovieDetail from './components/MovieDetail'
import './App.css'

export default function App() {
  const [query, setQuery] = useState('')
  const [movies, setMovies] = useState([])
  const [selectedId, setSelectedId] = useState(null)
  const [status, setStatus] = useState('loading') // loading | ok | error
  const [errorMsg, setErrorMsg] = useState('')
  const [stats, setStats] = useState(null)

  useEffect(() => {
    api.stats().then(setStats).catch(() => {})
  }, [])

  useEffect(() => {
    const handle = setTimeout(() => {
      setStatus('loading')
      api.listMovies(query)
        .then((data) => { setMovies(data); setStatus('ok') })
        .catch((e) => {
          setStatus('error')
          setErrorMsg(e instanceof ApiError ? e.message : 'Something went wrong loading titles.')
        })
    }, 250)
    return () => clearTimeout(handle)
  }, [query])

  function handleSelect(movieId, castMemberId) {
    // castMemberId reserved for future "explore person" deep links
    setSelectedId(movieId)
  }

  return (
    <div className="app-shell">
      <header className="app-header">
        <div className="brand">
          <span className="brand-mark">◎</span>
          <div>
            <h1>Reel Graph</h1>
            <p className="tagline">A movie connection explorer, powered by CognoDB</p>
          </div>
        </div>
        <div className="header-meta">
          {stats && (
            <span className="mono stat-pill">
              {stats.movies} movies · {stats.people} people · {stats.relationships} edges
            </span>
          )}
        </div>
      </header>

      <main className="app-main">
        <section className="rail">
          <SearchBar value={query} onChange={setQuery} />

          {status === 'error' && (
            <div className="panel-error">
              <strong>Can't reach the graph.</strong>
              <p>{errorMsg}</p>
              <p className="text-muted small">Start the backend (uvicorn app.main:app) and confirm your CognoDB credentials in backend/.env.</p>
            </div>
          )}

          {status === 'loading' && <div className="panel-empty">Querying CognoDB…</div>}

          {status === 'ok' && movies.length === 0 && (
            <div className="panel-empty">
              <strong>No titles match “{query}.”</strong>
              <p className="text-muted small">Try another title, or clear the search to browse everything.</p>
            </div>
          )}

          {status === 'ok' && (
            <div className="movie-grid">
              {movies.map((m) => (
                <MovieCard
                  key={m.id}
                  movie={m}
                  isSelected={m.id === selectedId}
                  onSelect={handleSelect}
                />
              ))}
            </div>
          )}
        </section>

        <section className="detail-pane">
          {selectedId ? (
            <MovieDetail movieId={selectedId} allMovies={movies} onSelectMovie={handleSelect} />
          ) : (
            <div className="detail-placeholder">
              <span className="placeholder-glyph">🎞</span>
              <h2>Pick a title to start exploring</h2>
              <p className="text-muted">
                See its cast &amp; crew, discover similar films through shared actors,
                or trace a path of connections to any other title in the graph.
              </p>
            </div>
          )}
        </section>
      </main>
    </div>
  )
}
