import React from 'react';
import GameConsole from './components/GameConsole';
import './App.css';

export default function App() {
  return (
    <div className="app">
      <header className="app-hero">
        <div className="app-hero__glow" aria-hidden="true" />
        <div className="app-hero__content">
          <h1 className="app-hero__title">AI Game Master</h1>
        </div>
      </header>

      <main className="app-main">
        <GameConsole />
      </main>

      <footer className="app-footer">
        <p>AI Game Master · Built with FastAPI + React + Claude</p>
      </footer>
    </div>
  );
}
