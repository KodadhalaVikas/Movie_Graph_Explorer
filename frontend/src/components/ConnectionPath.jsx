export default function ConnectionPath({ path }) {
  if (!path) return null
  const { nodes, hops } = path

  return (
    <div className="filmstrip-wrap">
      <div className="filmstrip">
        <div className="sprockets sprockets-top" aria-hidden="true">
          {Array.from({ length: 14 }).map((_, i) => <span key={i} />)}
        </div>
        <div className="filmstrip-track">
          {nodes.map((n, i) => (
            <div className="filmstrip-frame" key={`${n.id}-${i}`}>
              <div className={`node-dot node-${n.kind.toLowerCase()}`}>
                {n.kind === 'Movie' ? '🎬' : '★'}
              </div>
              <span className="node-label">{n.label}</span>
              <span className="node-kind">{n.kind}</span>
              {i < nodes.length - 1 && <div className="filmstrip-connector" />}
            </div>
          ))}
        </div>
        <div className="sprockets sprockets-bottom" aria-hidden="true">
          {Array.from({ length: 14 }).map((_, i) => <span key={i} />)}
        </div>
      </div>
      <p className="filmstrip-caption">
        <span className="mono">{hops}</span> hop{hops === 1 ? '' : 's'} of shared cast &amp; crew connect these two titles.
      </p>
    </div>
  )
}
