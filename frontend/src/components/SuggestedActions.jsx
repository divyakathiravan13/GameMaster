/**
 * components/SuggestedActions.jsx — Suggested action chips
 *
 * Renders exactly 3 clickable suggestion buttons.
 * Clicking a suggestion automatically submits it as the next action.
 */

import React from 'react';
import './SuggestedActions.css';

export default function SuggestedActions({ actions, onSelectAction, disabled }) {
  if (!actions || actions.length === 0) return null;

  return (
    <div className="suggested-actions">
      <div className="suggested-actions__label">What do you do?</div>
      <div className="suggested-actions__grid">
        {actions.map((action, idx) => (
          <button
            key={idx}
            className="btn btn-secondary suggested-action-chip"
            onClick={() => onSelectAction(action)}
            disabled={disabled}
          >
            {action}
          </button>
        ))}
      </div>
    </div>
  );
}
