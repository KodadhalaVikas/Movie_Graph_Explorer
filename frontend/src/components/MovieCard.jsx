export default function MovieCard({ movie, onSelect, isSelected, isTraceTarget }) {
  const initial = movie.title.charAt(0)
  return (
    <button
      className={`movie-card ${isSelected ? 'is-selected' : ''} ${isTraceTarget ? 'is-trace-target' : ''}`}
      onClick={() => onSelect(movie.id)}
      style={{ '--card-color': movie.color || '#3B5BA5' }}
    >
      <div className="movie-card-frame">
        <span className="movie-card-initial">{initial}</span>
        <div className="movie-card-sheen" />
      </div>
      <div className="movie-card-body">
        <h3>{movie.title}</h3>
        <div className="movie-card-meta">
          <span className="year">{movie.year}</span>
          {movie.rating != null && <span className="rating">★ {movie.rating}</span>}
        </div>
        {movie.genres?.length > 0 && (
          <div className="chip-row">
            {movie.genres.slice(0, 2).map((g) => (
              <span key={g} className="chip">{g}</span>
            ))}
          </div>
        )}
      </div>
    </button>
  )
}
