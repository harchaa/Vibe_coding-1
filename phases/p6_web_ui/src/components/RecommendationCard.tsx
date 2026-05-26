import type { BudgetTier, RecommendationCard as CardData } from '../types/recommendations';

interface Props {
  card: CardData;
}

const COST_SYMBOLS: Record<BudgetTier, string> = {
  low: '₹',
  medium: '₹₹',
  high: '₹₹₹',
};

export function RecommendationCard({ card }: Props) {
  const costSymbol = card.budget_tier ? COST_SYMBOLS[card.budget_tier] : null;
  const primaryCuisine = card.cuisines[0] ?? null;
  const featureTags = card.cuisines.slice(1);

  return (
    <article className="rec-card">
      <div className="rec-card__top">
        <div className="rec-card__rank" aria-label={`Rank ${card.rank}`}>
          {card.rank}
        </div>
        <div className="rec-card__info">
          <div className="rec-card__name-row">
            <h3 className="rec-card__name">{card.name}</h3>
            <button className="bookmark-btn" aria-label="Save restaurant" type="button">
              <BookmarkIcon />
            </button>
          </div>
          <div className="rec-card__badges">
            {card.rating !== null && (
              <span className="badge badge--rating">{card.rating.toFixed(1)} ★</span>
            )}
            {costSymbol && <span className="badge badge--cost">{costSymbol}</span>}
            {primaryCuisine && (
              <span className="badge badge--cuisine">{primaryCuisine}</span>
            )}
          </div>
        </div>
      </div>

      {featureTags.length > 0 && (
        <div className="rec-card__tags">
          {featureTags.map((tag) => (
            <span key={tag} className="feature-tag">
              {tag}
            </span>
          ))}
        </div>
      )}

      <p className="rec-card__explanation">"{card.explanation}"</p>

      <div className="rec-card__actions">
        <button className="btn-action btn-action--primary" type="button">
          Book a Table
        </button>
        <button className="btn-action btn-action--outline" type="button">
          View Menu
        </button>
      </div>
    </article>
  );
}

function BookmarkIcon() {
  return (
    <svg
      width="18"
      height="18"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M19 21l-7-5-7 5V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z" />
    </svg>
  );
}
