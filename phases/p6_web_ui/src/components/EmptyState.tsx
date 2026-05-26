interface Props {
  onReset?: () => void;
}

export function EmptyState({ onReset }: Props) {
  return (
    <div className="empty-state" role="status">
      <div className="empty-state__icon" aria-hidden="true">
        🔍
      </div>
      <h3 className="empty-state__title">No restaurants found</h3>
      <p className="empty-state__text">
        No restaurants match your current filters. Try broadening your search — lower the min
        rating, choose a different budget, or remove cuisine filters.
      </p>
      {onReset && (
        <button className="btn-secondary" onClick={onReset}>
          Reset filters
        </button>
      )}
    </div>
  );
}
