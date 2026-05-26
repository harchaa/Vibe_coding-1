import { useCallback, useEffect, useRef, useState } from 'react';
import './App.css';
import { fetchCuisines, fetchLocations, NoMatchesError, postRecommendations } from './api/client';
import { EmptyState } from './components/EmptyState';
import { ErrorBanner } from './components/ErrorBanner';
import { LoadingSkeleton } from './components/LoadingSkeleton';
import { PreferenceForm } from './components/PreferenceForm';
import { RecommendationCard } from './components/RecommendationCard';
import type { RecommendationRequest, RecommendationResponse } from './types/recommendations';

type Status = 'idle' | 'loading' | 'success' | 'empty' | 'error';

const FETCH_COUNT = 10;
const PAGE_SIZE = 5;

export default function App() {
  const [locations, setLocations] = useState<string[]>([]);
  const [cuisines, setCuisines] = useState<string[]>([]);
  const [status, setStatus] = useState<Status>('idle');
  const [allResults, setAllResults] = useState<RecommendationResponse | null>(null);
  const [displayCount, setDisplayCount] = useState(PAGE_SIZE);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [lastRequest, setLastRequest] = useState<RecommendationRequest | null>(null);
  const abortRef = useRef<AbortController | null>(null);
  const resultsRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    Promise.all([fetchLocations(), fetchCuisines()])
      .then(([locs, cuiz]) => {
        setLocations(locs.sort());
        setCuisines(cuiz.sort());
      })
      .catch((err: unknown) => {
        console.error('Failed to load metadata:', err);
      });
  }, []);

  const submit = useCallback(async (req: RecommendationRequest) => {
    abortRef.current?.abort();
    const ctrl = new AbortController();
    abortRef.current = ctrl;

    setStatus('loading');
    setAllResults(null);
    setDisplayCount(PAGE_SIZE);
    setErrorMsg(null);
    setLastRequest(req);

    try {
      const data = await postRecommendations({ ...req, top_k: FETCH_COUNT }, ctrl.signal);
      setAllResults(data);
      setStatus('success');
      setTimeout(() => {
        resultsRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 50);
    } catch (err) {
      if ((err as Error).name === 'AbortError') return;
      if (err instanceof NoMatchesError) {
        setStatus('empty');
      } else {
        setStatus('error');
        setErrorMsg((err as Error).message ?? 'Something went wrong. Please try again.');
      }
    }
  }, []);

  const retry = useCallback(() => {
    if (lastRequest) submit(lastRequest);
  }, [lastRequest, submit]);

  const reset = useCallback(() => {
    setStatus('idle');
    setAllResults(null);
    setErrorMsg(null);
  }, []);

  const loadMore = useCallback(() => {
    setDisplayCount((c) => c + PAGE_SIZE);
  }, []);

  const isSearched = status !== 'idle';
  const displayedCards = allResults?.recommendations.slice(0, displayCount) ?? [];
  const hasMore = status === 'success' && displayCount < (allResults?.recommendations.length ?? 0);

  return (
    <div className="app">
      <nav className="navbar">
        <div className="navbar-logo">Zomato AI</div>
        <div className="navbar-links">
          <button className="nav-link nav-link--active" type="button">Discover</button>
          <button className="nav-link" type="button">Trending</button>
          <button className="nav-link" type="button">Nearby</button>
        </div>
        <div className="navbar-actions">
          <button className="icon-btn" aria-label="Notifications" type="button">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
              <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
              <path d="M13.73 21a2 2 0 0 1-3.46 0" />
            </svg>
          </button>
          <button className="icon-btn icon-btn--circle" aria-label="Account" type="button">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
              <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
              <circle cx="12" cy="7" r="4" />
            </svg>
          </button>
        </div>
      </nav>

      {/* app-body switches between centered hero and two-column grid */}
      <div className={`app-body ${isSearched ? 'app-body--searched' : 'app-body--idle'}`}>

        {/* form-wrap always stays mounted — React keeps state across layout change */}
        <div className={`form-wrap ${isSearched ? 'form-wrap--sidebar' : 'form-wrap--hero'}`}>
          {isSearched ? (
            <div className="form-wrap__head">
              <h2 className="form-wrap__title">Culinary Concierge</h2>
              <p className="form-wrap__subtitle">Refine your AI search</p>
            </div>
          ) : (
            <div className="form-wrap__head form-wrap__head--hero">
              <h1 className="hero-title">Culinary Concierge</h1>
              <p className="hero-subtitle">Find your next favorite meal with AI-powered precision.</p>
            </div>
          )}
          <PreferenceForm
            locations={locations}
            availableCuisines={cuisines}
            loading={status === 'loading'}
            onSubmit={submit}
            compact={isSearched}
          />
        </div>

        {/* Results panel — only rendered after first search */}
        {isSearched && (
          <main className="results-panel" ref={resultsRef} aria-live="polite">
            {status === 'loading' && (
              <div className="results-content">
                <div className="results-header">
                  <h2 className="results-title">Top Recommendations</h2>
                  <p className="results-subtitle">Searching with AI…</p>
                </div>
                <LoadingSkeleton count={PAGE_SIZE} />
              </div>
            )}

            {status === 'empty' && <EmptyState onReset={reset} />}

            {status === 'error' && errorMsg && (
              <ErrorBanner message={errorMsg} onRetry={retry} />
            )}

            {status === 'success' && allResults && (
              <div className="results-content">
                <div className="results-header">
                  <h2 className="results-title">Top Recommendations</h2>
                  <p className="results-subtitle">
                    Based on your refined preferences and AI culinary analysis.
                  </p>
                </div>
                <div className="card-list">
                  {displayedCards.map((card) => (
                    <RecommendationCard key={card.rank} card={card} />
                  ))}
                </div>
                {hasMore && (
                  <button className="discover-more-btn" onClick={loadMore} type="button">
                    Discover More Recommendations ↓
                  </button>
                )}
              </div>
            )}
          </main>
        )}
      </div>
    </div>
  );
}
