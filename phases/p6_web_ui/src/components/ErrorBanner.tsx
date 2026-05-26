interface Props {
  message: string;
  onRetry?: () => void;
}

export function ErrorBanner({ message, onRetry }: Props) {
  return (
    <div className="error-banner" role="alert">
      <span className="error-banner__icon" aria-hidden="true">
        ⚠️
      </span>
      <div className="error-banner__body">
        <p className="error-banner__message">{message}</p>
        {onRetry && (
          <button className="btn-secondary btn-secondary--sm" onClick={onRetry}>
            Try again
          </button>
        )}
      </div>
    </div>
  );
}
