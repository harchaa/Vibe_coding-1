export function LoadingSkeleton({ count = 5 }: { count?: number }) {
  return (
    <div className="skeleton-list" aria-busy="true" aria-label="Loading results">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="skeleton-card">
          <div className="skeleton-top">
            <div className="skeleton-rank" />
            <div className="skeleton-info">
              <div className="skeleton-line skeleton-line--title" />
              <div className="skeleton-badges">
                <div className="skeleton-badge" />
                <div className="skeleton-badge" />
                <div className="skeleton-badge skeleton-badge--wide" />
              </div>
            </div>
          </div>
          <div className="skeleton-tags">
            <div className="skeleton-tag" />
            <div className="skeleton-tag" />
          </div>
          <div className="skeleton-line skeleton-line--body" />
          <div className="skeleton-line skeleton-line--body-short" />
          <div className="skeleton-actions">
            <div className="skeleton-btn" />
            <div className="skeleton-btn" />
          </div>
        </div>
      ))}
    </div>
  );
}
