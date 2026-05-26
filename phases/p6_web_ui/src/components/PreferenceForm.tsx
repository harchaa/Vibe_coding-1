import { useEffect, useRef, useState } from 'react';
import type { RecommendationRequest } from '../types/recommendations';

interface Props {
  locations: string[];
  availableCuisines: string[];
  loading: boolean;
  onSubmit: (req: RecommendationRequest) => void;
  compact?: boolean;
}

const MAX_COST = 6000;
const NO_LIMIT_SENTINEL = 999999;
const COST_STEP = 50;
const DEFAULT_MAX_COST = 2000;

export function PreferenceForm({
  locations,
  availableCuisines,
  loading,
  onSubmit,
  compact = false,
}: Props) {
  // --- Locality multi-select ---
  const [selectedLocalities, setSelectedLocalities] = useState<string[]>([]);
  const [localityOpen, setLocalityOpen] = useState(false);
  const [localitySearch, setLocalitySearch] = useState('');
  const localityRef = useRef<HTMLDivElement>(null);
  const localityInputRef = useRef<HTMLInputElement>(null);

  // --- Budget ---
  const [minCost, setMinCost] = useState(0);
  const [maxCost, setMaxCost] = useState(DEFAULT_MAX_COST);

  // --- Cuisine multi-select ---
  const [selectedCuisines, setSelectedCuisines] = useState<string[]>([]);
  const [cuisineOpen, setCuisineOpen] = useState(false);
  const [cuisineSearch, setCuisineSearch] = useState('');
  const cuisineRef = useRef<HTMLDivElement>(null);

  // --- Other ---
  const [minRating, setMinRating] = useState(0);
  const [additionalPrefs, setAdditionalPrefs] = useState('');

  useEffect(() => {
    const handleClick = (e: MouseEvent) => {
      if (cuisineRef.current && !cuisineRef.current.contains(e.target as Node)) {
        setCuisineOpen(false);
        setCuisineSearch('');
      }
      if (localityRef.current && !localityRef.current.contains(e.target as Node)) {
        setLocalityOpen(false);
        setLocalitySearch('');
      }
    };
    document.addEventListener('mousedown', handleClick);
    return () => document.removeEventListener('mousedown', handleClick);
  }, []);

  // Localities not yet chosen, filtered by search
  const filteredLocalities = locations.filter(
    (l) =>
      !selectedLocalities.includes(l) &&
      l.toLowerCase().includes(localitySearch.toLowerCase()),
  );

  const addLocality = (loc: string) => {
    setSelectedLocalities((prev) => [...prev, loc]);
    setLocalitySearch('');          // reset search immediately
    setLocalityOpen(true);          // keep dropdown open for next pick
    localityInputRef.current?.focus();
  };

  const removeLocality = (loc: string) => {
    setSelectedLocalities((prev) => prev.filter((l) => l !== loc));
  };

  const filteredCuisines = availableCuisines.filter((c) =>
    c.toLowerCase().includes(cuisineSearch.toLowerCase()),
  );

  const toggleCuisine = (cuisine: string) => {
    setSelectedCuisines((prev) =>
      prev.includes(cuisine) ? prev.filter((c) => c !== cuisine) : [...prev, cuisine],
    );
  };

  const removeCuisine = (cuisine: string) => {
    setSelectedCuisines((prev) => prev.filter((c) => c !== cuisine));
  };

  const handleMinCost = (v: number) => setMinCost(Math.min(v, maxCost - COST_STEP));
  const handleMaxCost = (v: number) => setMaxCost(Math.max(v, minCost + COST_STEP));

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (selectedLocalities.length === 0) return;
    onSubmit({
      localities: selectedLocalities,
      min_cost: minCost,
      max_cost: maxCost === MAX_COST ? NO_LIMIT_SENTINEL : maxCost,
      cuisines: selectedCuisines,
      min_rating: minRating,
      additional_preferences: additionalPrefs.trim() || undefined,
    });
  };

  const ratingPct = (minRating / 5) * 100;
  const minPct = (minCost / MAX_COST) * 100;
  const maxPct = (maxCost / MAX_COST) * 100;
  const ratingLabel = minRating === 0 ? 'Any' : `${minRating.toFixed(1)}+ ★`;
  const maxLabel = maxCost === MAX_COST ? '₹6,000+' : `₹${maxCost.toLocaleString('en-IN')}`;
  const costLabel = `₹${minCost.toLocaleString('en-IN')} – ${maxLabel}`;

  return (
    <form
      className={`pref-form${compact ? ' pref-form--compact' : ''}`}
      onSubmit={handleSubmit}
      noValidate
    >
      <div className="form-main-grid">
        {/* Left column */}
        <div className="form-col">

          {/* Locality multi-select combobox */}
          <div className="form-field">
            <label className="form-label" htmlFor="locality-input">
              {compact ? 'LOCALITIES' : 'Areas in Bengaluru'}
            </label>
            <div className="locality-picker" ref={localityRef}>
              {/* Selected chips */}
              {selectedLocalities.length > 0 && (
                <div className="chip-list">
                  {selectedLocalities.map((loc) => (
                    <span key={loc} className="chip">
                      {loc}
                      <button
                        type="button"
                        className="chip-remove"
                        onClick={() => removeLocality(loc)}
                        aria-label={`Remove ${loc}`}
                      >
                        ×
                      </button>
                    </span>
                  ))}
                </div>
              )}

              {/* Search input */}
              <div className="locality-combobox">
                <svg
                  className="locality-icon"
                  width="14"
                  height="14"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z" />
                  <circle cx="12" cy="10" r="3" />
                </svg>
                <input
                  id="locality-input"
                  ref={localityInputRef}
                  type="text"
                  className="locality-combobox__input"
                  placeholder={
                    selectedLocalities.length === 0
                      ? 'Type to search (HSR, Indiranagar…)'
                      : 'Add another area…'
                  }
                  value={localitySearch}
                  onChange={(e) => {
                    setLocalitySearch(e.target.value);
                    setLocalityOpen(true);
                  }}
                  onFocus={() => setLocalityOpen(true)}
                  autoComplete="off"
                />
                <svg width="11" height="7" viewBox="0 0 12 8" fill="none" className="locality-chevron">
                  <path
                    d={localityOpen ? 'M11 7L6 2L1 7' : 'M1 1l5 5 5-5'}
                    stroke="#999"
                    strokeWidth="1.5"
                    strokeLinecap="round"
                  />
                </svg>
              </div>

              {/* Dropdown list */}
              {localityOpen && (
                <div className="locality-dropdown">
                  <div className="locality-list">
                    {filteredLocalities.length === 0 ? (
                      <p className="locality-empty">
                        {localitySearch
                          ? `No results for "${localitySearch}"`
                          : 'All areas already selected'}
                      </p>
                    ) : (
                      filteredLocalities.map((loc) => (
                        <button
                          key={loc}
                          type="button"
                          className="locality-option"
                          onMouseDown={(e) => {
                            e.preventDefault(); // keep input focus
                            addLocality(loc);
                          }}
                        >
                          {loc}
                        </button>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Cuisine picker */}
          <div className="form-field">
            <label className="form-label">{compact ? 'CUISINE' : 'Cuisine'}</label>
            <div className="cuisine-picker" ref={cuisineRef}>
              {selectedCuisines.length > 0 && (
                <div className="chip-list">
                  {selectedCuisines.map((c) => (
                    <span key={c} className="chip">
                      {c}
                      <button
                        type="button"
                        className="chip-remove"
                        onClick={() => removeCuisine(c)}
                        aria-label={`Remove ${c}`}
                      >
                        ×
                      </button>
                    </span>
                  ))}
                </div>
              )}
              <button
                type="button"
                className="cuisine-trigger"
                onClick={() => setCuisineOpen((o) => !o)}
                aria-expanded={cuisineOpen}
              >
                <span>Add cuisine…</span>
                <svg width="11" height="7" viewBox="0 0 12 8" fill="none">
                  <path
                    d={cuisineOpen ? 'M11 7L6 2L1 7' : 'M1 1l5 5 5-5'}
                    stroke="#999"
                    strokeWidth="1.5"
                    strokeLinecap="round"
                  />
                </svg>
              </button>
              {cuisineOpen && (
                <div className="cuisine-dropdown">
                  <input
                    type="text"
                    className="cuisine-search"
                    placeholder="Search cuisines…"
                    value={cuisineSearch}
                    onChange={(e) => setCuisineSearch(e.target.value)}
                    autoFocus
                  />
                  <div className="cuisine-list">
                    {filteredCuisines.length === 0 ? (
                      <p className="cuisine-empty">No cuisines found</p>
                    ) : (
                      filteredCuisines.map((c) => (
                        <label key={c} className="cuisine-option">
                          <input
                            type="checkbox"
                            checked={selectedCuisines.includes(c)}
                            onChange={() => toggleCuisine(c)}
                          />
                          <span>{c}</span>
                        </label>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Right column */}
        <div className="form-col">
          {/* Dual-handle budget slider */}
          <div className="form-field">
            <div className="field-label-row">
              <label className="form-label">
                {compact ? 'BUDGET RANGE' : 'Budget Range'}
              </label>
              <span className="field-value brand-value">{costLabel}</span>
            </div>
            <div className="dual-range">
              <div className="dual-range__track" />
              <div
                className="dual-range__fill"
                style={{ left: `${minPct}%`, right: `${100 - maxPct}%` }}
              />
              <input
                type="range"
                min={0}
                max={MAX_COST}
                step={COST_STEP}
                value={minCost}
                onChange={(e) => handleMinCost(parseInt(e.target.value))}
                className="dual-range__input dual-range__input--min"
                aria-label="Minimum budget"
              />
              <input
                type="range"
                min={0}
                max={MAX_COST}
                step={COST_STEP}
                value={maxCost}
                onChange={(e) => handleMaxCost(parseInt(e.target.value))}
                className="dual-range__input dual-range__input--max"
                aria-label="Maximum budget"
              />
            </div>
            {!compact && (
              <div className="range-ticks">
                <span>₹0</span>
                <span>₹3,000</span>
                <span>₹6,000+</span>
              </div>
            )}
          </div>

          {/* Min rating slider */}
          <div className="form-field">
            <div className="field-label-row">
              <label className="form-label" htmlFor="pref-rating">
                {compact ? 'MIN RATING' : 'Minimum Rating'}
              </label>
              <span className="field-value green-value">{ratingLabel}</span>
            </div>
            <input
              id="pref-rating"
              type="range"
              min={0}
              max={5}
              step={0.1}
              value={minRating}
              onChange={(e) => setMinRating(parseFloat(e.target.value))}
              className="form-range"
              style={{ '--range-pct': `${ratingPct}%` } as React.CSSProperties}
            />
          </div>
        </div>
      </div>

      {/* Anything else — full width */}
      <div className="form-field">
        <label className="form-label" htmlFor="pref-extra">
          {compact ? 'ANYTHING ELSE?' : 'Anything else?'}
        </label>
        <textarea
          id="pref-extra"
          className="form-textarea"
          placeholder="e.g. Pet friendly, roof-top seating, vegan options…"
          value={additionalPrefs}
          onChange={(e) => setAdditionalPrefs(e.target.value)}
          maxLength={500}
          rows={3}
        />
      </div>

      <div className={compact ? '' : 'hero-submit-wrap'}>
        <button
          type="submit"
          className="btn-primary"
          disabled={selectedLocalities.length === 0 || loading}
        >
          {loading ? (
            <>
              <span className="btn-spinner" aria-hidden="true" />
              Searching…
            </>
          ) : (
            <>
              <CutleryIcon />
              Find Restaurants
            </>
          )}
        </button>
      </div>
    </form>
  );
}

function CutleryIcon() {
  return (
    <svg
      width="15"
      height="15"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2" />
      <path d="M7 2v20" />
      <path d="M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3zm0 0v7" />
    </svg>
  );
}
