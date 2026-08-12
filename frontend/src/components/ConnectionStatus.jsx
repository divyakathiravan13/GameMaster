/**
 * components/ConnectionStatus.jsx — Backend connection indicator
 *
 * Stage 0 acceptance criterion:
 * "Frontend can reach backend"
 *
 * This component:
 * 1. Calls /health/detailed on mount
 * 2. Shows a status badge (Connected / Connecting / Error)
 * 3. Shows DB status, version, and environment
 * 4. Provides a manual "Re-check" button
 */

import { useState, useEffect, useCallback } from 'react';
import { checkDetailedHealth } from '../services/api';
import './ConnectionStatus.css';

export default function ConnectionStatus() {
  const [status, setStatus] = useState('loading'); // 'loading' | 'ok' | 'error'
  const [details, setDetails] = useState(null);
  const [lastChecked, setLastChecked] = useState(null);
  const [isChecking, setIsChecking] = useState(false);

  const runCheck = useCallback(async () => {
    setIsChecking(true);
    setStatus('loading');

    const { data, error } = await checkDetailedHealth();

    if (error || !data) {
      setStatus('error');
      setDetails({ error: error || 'No response from backend.' });
    } else {
      setStatus(data.status === 'ok' ? 'ok' : 'error');
      setDetails(data);
    }

    setLastChecked(new Date());
    setIsChecking(false);
  }, []);

  // Auto-check on mount
  useEffect(() => {
    runCheck();
  }, [runCheck]);

  const statusLabel = {
    loading: 'Connecting...',
    ok:      'Backend Connected',
    error:   'Backend Unreachable',
  }[status];

  return (
    <div className={`connection-status card connection-status--${status}`} role="status">
      <div className="connection-status__header">
        <div className="connection-status__indicator">
          <span className={`status-dot ${status === 'loading' ? 'loading' : status === 'ok' ? 'ok' : 'error'}`} />
          <span className="connection-status__label">{statusLabel}</span>
        </div>
        <button
          id="btn-recheck-health"
          className="btn btn-secondary connection-status__recheck"
          onClick={runCheck}
          disabled={isChecking}
          aria-label="Re-check backend connection"
        >
          {isChecking ? '⟳ Checking...' : '↺ Re-check'}
        </button>
      </div>

      {details && (
        <div className="connection-status__details fade-in">
          {status === 'error' ? (
            <div className="connection-status__error-msg">
              ⚠ {details.error || 'Could not reach the backend. Is it running?'}
              <div className="connection-status__hint">
                Run: <code>cd backend && uvicorn main:app --reload --port 8000</code>
              </div>
            </div>
          ) : (
            <div className="connection-status__grid">
              <div className="connection-status__item">
                <span className="connection-status__key">Database</span>
                <span className={`connection-status__val connection-status__val--${details.database === 'ok' ? 'ok' : 'error'}`}>
                  {details.database}
                </span>
              </div>
              <div className="connection-status__item">
                <span className="connection-status__key">Environment</span>
                <span className="connection-status__val">{details.environment}</span>
              </div>
              <div className="connection-status__item">
                <span className="connection-status__key">Version</span>
                <span className="connection-status__val mono">{details.version}</span>
              </div>
              <div className="connection-status__item">
                <span className="connection-status__key">Message</span>
                <span className="connection-status__val">{details.message}</span>
              </div>
            </div>
          )}
        </div>
      )}

      {lastChecked && (
        <div className="connection-status__time mono">
          Last checked: {lastChecked.toLocaleTimeString()}
        </div>
      )}
    </div>
  );
}
