/**
 * components/GameConsole.jsx — Text-based adventure log and command prompt
 *
 * This handles:
 * 1. Rendering the scrolling game log (player actions and narrations).
 * 2. An input form for natural language inputs.
 * 3. Connecting to the backend to submit actions.
 * 4. Displaying fallback mock status/warning boxes.
 */

import React, { useState, useRef, useEffect } from 'react';
import { sendAction } from '../services/api';
import SuggestedActions from './SuggestedActions';
import './GameConsole.css';

export default function GameConsole() {
  const [log, setLog] = useState([
    {
      type: 'narration',
      text: "Welcome to Eldoria. Type where you want to go, or pick a suggestion to begin.",
      actionType: 'exploration',
      tags: ['start']
    }
  ]);
  const [suggestions, setSuggestions] = useState([
    "Go to the Whispering Hearth Tavern",
    "Walk to the Eldoria Archive",
    "Inspect the streets"
  ]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);
  const [modeInfo, setModeInfo] = useState({ mode: 'mock', message: 'Ready' });

  const logEndRef = useRef(null);

  // Auto scroll to bottom of the console log
  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [log, isLoading]);

  const handleSubmitAction = async (actionText) => {
    if (!actionText.trim() || isLoading) return;

    setIsLoading(true);
    setErrorMsg(null);

    // 1. Add player action to the logs
    setLog(prev => [...prev, { type: 'player', text: actionText }]);
    setInputValue('');

    // 2. Call backend
    const { data, error } = await sendAction(actionText);

    if (error || !data) {
      setErrorMsg(error || "Could not reach the game server.");
      setIsLoading(false);
      return;
    }

    // 3. Add narration response to the logs
    setLog(prev => [...prev, {
      type: 'narration',
      text: data.narrative,
      actionType: data.action_type,
      tags: data.event_tags,
      intents: data.intents
    }]);

    // 4. Update suggestions and mode warning info
    setSuggestions(data.suggested_actions || []);
    setModeInfo({
      mode: data.mode,
      message: data.message
    });
    setIsLoading(false);
  };

  const handleFormSubmit = (e) => {
    e.preventDefault();
    handleSubmitAction(inputValue);
  };

  return (
    <div className="game-console card">
      {/* Mode / Warning Banner */}
      {modeInfo.message && (
        <div className={`console-banner console-banner--${modeInfo.mode}`}>
          {modeInfo.mode === 'mock' ? 'ℹ ' : '⚡ '}
          {modeInfo.message}
        </div>
      )}

      {/* Log History */}
      <div className="console-log" role="log" aria-live="polite">
        {log.map((entry, idx) => (
          <div key={idx} className={`log-entry log-entry--${entry.type} fade-in`}>
            {entry.type === 'player' ? (
              <div className="player-bubble">
                <span className="player-symbol">{'>'}</span> {entry.text}
              </div>
            ) : (
              <div className="narration-text">
                {entry.text}
                {entry.tags && entry.tags.length > 0 && (
                  <div className="entry-meta mono">
                    <span>Tags: {entry.tags.join(', ')}</span>
                    {entry.actionType && <span> · Type: {entry.actionType}</span>}
                    {entry.intents && entry.intents.length > 0 && (
                      <span className="intents-badge">
                        Intents: {entry.intents.map(i => `${i.type}(${i.item_id || i.npc_id || ''})`).join(', ')}
                      </span>
                    )}
                  </div>
                )}
              </div>
            )}
          </div>
        ))}

        {isLoading && (
          <div className="log-entry log-entry--loading">
            <span className="status-dot loading" /> The Game Master is formulating the narrative...
          </div>
        )}

        {errorMsg && (
          <div className="log-entry log-entry--error">
            ⚠ {errorMsg}
          </div>
        )}

        <div ref={logEndRef} />
      </div>

      {/* Suggested Quick Actions */}
      <SuggestedActions
        actions={suggestions}
        onSelectAction={handleSubmitAction}
        disabled={isLoading}
      />

      {/* Command Input Form */}
      <form onSubmit={handleFormSubmit} className="console-input-form">
        <span className="prompt-arrow">{'>'}</span>
        <input
          type="text"
          className="console-input"
          placeholder={isLoading ? "Please wait..." : "Type your action and press Enter..."}
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          disabled={isLoading}
          autoFocus
          maxLength={400}
        />
        <button
          type="submit"
          className="btn btn-primary console-submit-btn"
          disabled={isLoading || !inputValue.trim()}
        >
          Send
        </button>
      </form>
    </div>
  );
}
