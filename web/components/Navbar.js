'use client';
import { useState } from 'react';

export default function Navbar() {
  const [isOpen, setIsOpen] = useState(false);

  const toggleMenu = () => {
    setIsOpen(!isOpen);
  };

  const closeMenu = () => {
    setIsOpen(false);
  };

  return (
    <>
      <button className={`sidebar-toggle ${isOpen ? 'open' : ''}`} onClick={toggleMenu} aria-label="Toggle Menu">
        <span></span>
        <span></span>
        <span></span>
      </button>

      <nav className={`sidebar ${isOpen ? 'open' : ''}`}>
        <div className="sidebar-header">
          <a className="sidebar-logo" href="/" onClick={closeMenu}>
            <img src="/havenmud-logo.png" alt="Haven of the Embraced" style={{ maxWidth: '100%', height: 'auto' }} />
          </a>
        </div>
        
        <ul className="sidebar-links">
          <li><a href="/" onClick={closeMenu}>Home</a></li>
          <li><a href="/play" onClick={closeMenu} style={{ color: 'var(--ember)', fontWeight: 'bold' }}>Play in Browser</a></li>
          <li><a href="/getting-started" onClick={closeMenu}>Getting Started</a></li>
          <li><a href="/setting" onClick={closeMenu}>Theme and Setting</a></li>
          <li><a href="/mechanics" onClick={closeMenu}>Systems and Drama</a></li>
          <li><a href="/wiki" onClick={closeMenu}>Wiki & Help</a></li>
          <li><a href="/#who" onClick={closeMenu}>Who's Online</a></li>
          <li><a href="/#connect" onClick={closeMenu}>Connect</a></li>
          <li className="discord-link">
            <a href="https://discord.gg/s9W2RjB" target="_blank" rel="noopener noreferrer" onClick={closeMenu}>Discord</a>
          </li>
          <li>
            <a href="https://www.reddit.com/r/havenoftheembraced/" target="_blank" rel="noopener noreferrer" onClick={closeMenu}>Reddit</a>
          </li>
          <li>
            <a href="https://github.com/Haven-of-the-Embraced/src" target="_blank" rel="noopener noreferrer" onClick={closeMenu}>GitHub</a>
          </li>
          <li className="issues-link" style={{ marginTop: 'auto', paddingTop: '2rem' }}>
            <a href="https://github.com/Haven-of-the-Embraced/src/issues" target="_blank" rel="noopener noreferrer" onClick={closeMenu} style={{ fontSize: '0.8rem', color: 'var(--dust)', textTransform: 'none', letterSpacing: '0' }}>Got ideas / bugs?</a>
          </li>
        </ul>

        <div className="sidebar-footer">
          <div>Est. 2004</div>
          <div>Dark Ages MUD</div>
        </div>
      </nav>

      {/* Overlay for mobile when sidebar is open */}
      <div className={`sidebar-overlay ${isOpen ? 'open' : ''}`} onClick={closeMenu}></div>
    </>
  );
}
