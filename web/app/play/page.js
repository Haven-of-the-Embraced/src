'use client';
import { useEffect, useRef, useState } from 'react';
import { Terminal } from '@xterm/xterm';
import { FitAddon } from '@xterm/addon-fit';
import { WebLinksAddon } from '@xterm/addon-web-links';
import '@xterm/xterm/css/xterm.css';
import './play.css';

export default function Play() {
  const terminalRef = useRef(null);
  const [status, setStatus] = useState('Disconnected');
  const wsRef = useRef(null);

  const [inputValue, setInputValue] = useState('');
  const [history, setHistory] = useState([]);
  const [historyIndex, setHistoryIndex] = useState(-1);
  const [vitals, setVitals] = useState(null);
  const [room, setRoom] = useState(null);
  const inputRef = useRef(null);

  useEffect(() => {
    if (!terminalRef.current) return;

    // Initialize Xterm.js
    const term = new Terminal({
      cursorBlink: true,
      fontFamily: '"Share Tech Mono", monospace',
      fontSize: 16,
      theme: {
        background: '#08060a',
        foreground: '#c8bfd4',
        cursor: '#b0b5c0',
        black: '#1e1a28',
        red: '#801a35',
        green: '#6b6080', 
        yellow: '#a69f94',
        blue: '#7289da',
        magenta: '#a61f43',
        cyan: '#7060a0',
        white: '#e8e0f0',
      },
    });

    const fitAddon = new FitAddon();
    term.loadAddon(fitAddon);
    term.loadAddon(new WebLinksAddon());

    term.open(terminalRef.current);
    fitAddon.fit();

    const resizeObserver = new ResizeObserver(() => {
      // Small timeout ensures container dimensions have settled before calculating fit
      setTimeout(() => fitAddon.fit(), 50);
    });
    resizeObserver.observe(terminalRef.current);

    const connect = () => {
      setStatus('Connecting...');
      const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
      const ws = new WebSocket(`${protocol}//${window.location.host}/api/ws`);
      wsRef.current = ws;

      ws.binaryType = 'arraybuffer';

      ws.onopen = () => {
        setStatus('Connected');
        if (inputRef.current) {
          inputRef.current.focus();
        }
      };

      ws.onmessage = (event) => {
        if (event.data instanceof ArrayBuffer) {
          const data = new Uint8Array(event.data);
          term.write(data);
        } else if (typeof event.data === 'string' && event.data.startsWith('GMCP:')) {
          const gmcpPayload = event.data.substring(5);
          const spaceIdx = gmcpPayload.indexOf(' ');
          if (spaceIdx > -1) {
            const pkg = gmcpPayload.substring(0, spaceIdx);
            const jsonStr = gmcpPayload.substring(spaceIdx + 1);
            try {
              const data = JSON.parse(jsonStr);
              if (pkg === 'Char.Vitals') {
                setVitals(data);
              } else if (pkg === 'Room.Info') {
                setRoom(data);
              }
            } catch (e) {
              console.error('Failed to parse GMCP JSON:', e);
            }
          }
        }
      };

      ws.onclose = () => {
        setStatus('Disconnected');
      };

      ws.onerror = (err) => {
        console.error('WebSocket Error: ', err);
      };

      // Pass raw keystrokes from the terminal directly (if it has focus)
      term.onData((data) => {
        if (ws.readyState === WebSocket.OPEN) {
          ws.send(data);
        }
      });
    };

    connect();

    return () => {
      resizeObserver.disconnect();
      if (wsRef.current) {
        wsRef.current.close();
      }
      term.dispose();
    };
  }, []);

  const handleInputSubmit = (e) => {
    e.preventDefault();
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(inputValue + '\r\n');
      
      // We often don't want to locally echo the command here because the MUD might do it,
      // but ROM MUDs typically don't echo commands back automatically.
      // However, we'll let the user see what they typed in the terminal for clarity:
      // term.write(inputValue + '\r\n'); // Optional local echo
      
      if (inputValue.trim() !== '') {
        setHistory(prev => [inputValue, ...prev].slice(0, 50));
      }
      setInputValue('');
      setHistoryIndex(-1);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'ArrowUp') {
      e.preventDefault();
      if (history.length > 0 && historyIndex < history.length - 1) {
        const newIndex = historyIndex + 1;
        setHistoryIndex(newIndex);
        setInputValue(history[newIndex]);
      }
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      if (historyIndex > 0) {
        const newIndex = historyIndex - 1;
        setHistoryIndex(newIndex);
        setInputValue(history[newIndex]);
      } else if (historyIndex === 0) {
        setHistoryIndex(-1);
        setInputValue('');
      }
    }
  };

  // Keep focus on input when clicking terminal background
  const handleTerminalClick = () => {
    if (inputRef.current) {
      inputRef.current.focus();
    }
  };

  return (
    <div className="play-container">
      <div className="play-header">
        <h1 className="play-title">Haven of the Embraced</h1>
        <div className={`status-indicator ${status.toLowerCase()}`}>
          {status}
        </div>
      </div>
      
      <div className="terminal-wrapper" ref={terminalRef} onClick={handleTerminalClick}>
        {(vitals || room) && (
          <div className="play-hud">
            {room && (
              <div className="hud-room">
                <span className="room-name">{room.name}</span>
                <span className="room-area">{room.area}</span>
              </div>
            )}
            {vitals && (
              <div className="hud-vitals">
                <div className="vital-bar hp" style={{"--percent": `${Math.max(0, Math.min(100, (vitals.hp / (vitals.maxhp || 1)) * 100))}%`}}>
                  <div className="vital-fill"></div>
                  <span className="vital-text">HP {vitals.hp}/{vitals.maxhp}</span>
                </div>
                <div className="vital-bar mana" style={{"--percent": `${Math.max(0, Math.min(100, (vitals.mana / (vitals.maxmana || 1)) * 100))}%`}}>
                  <div className="vital-fill"></div>
                  <span className="vital-text">MN {vitals.mana}/{vitals.maxmana}</span>
                </div>
                <div className="vital-bar move" style={{"--percent": `${Math.max(0, Math.min(100, (vitals.move / (vitals.maxmove || 1)) * 100))}%`}}>
                  <div className="vital-fill"></div>
                  <span className="vital-text">MV {vitals.move}/{vitals.maxmove}</span>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
      
      <form className="play-input-form" onSubmit={handleInputSubmit}>
        <span className="play-prompt-char">&gt;</span>
        <input 
          ref={inputRef}
          type="text" 
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          onKeyDown={handleKeyDown}
          className="play-input-field"
          placeholder="Enter command here..."
          autoFocus
          autoComplete="off"
          spellCheck="false"
          disabled={status !== 'Connected'}
        />
        <button type="submit" className="play-submit-btn" disabled={status !== 'Connected'}>
          Send
        </button>
      </form>

      {status === 'Disconnected' && (
        <div className="reconnect-overlay">
          <button 
            className="btn-primary"
            onClick={() => window.location.reload()}
          >
            Reconnect
          </button>
        </div>
      )}
    </div>
  );
}
