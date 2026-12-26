'use client';

import { useState, useEffect } from 'react';

export default function WhoIsOnline() {
  const [players, setPlayers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchWho = async () => {
      try {
        const res = await fetch('/api/who');
        const data = await res.json();
        if (data.players) {
          setPlayers(data.players);
        } else {
          setError(data.error);
        }
      } catch (err) {
        setError('Failed to fetch who list');
      } finally {
        setLoading(false);
      }
    };

    fetchWho();
    // Refresh every 10 seconds
    const interval = setInterval(fetchWho, 10000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="who-container" style={{
      background: 'rgba(10, 10, 15, 0.7)',
      backdropFilter: 'blur(10px)',
      border: '1px solid rgba(255, 255, 255, 0.05)',
      borderRadius: '12px',
      padding: '1.5rem',
      color: '#fff',
      boxShadow: '0 8px 32px 0 rgba(0, 0, 0, 0.5)',
      marginTop: '2rem'
    }}>
      <h3 style={{ 
        marginTop: 0, 
        borderBottom: '1px solid rgba(255, 255, 255, 0.1)', 
        paddingBottom: '0.75rem',
        color: '#ff5555',
        textTransform: 'uppercase',
        letterSpacing: '2px',
        fontSize: '1.2rem',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center'
      }}>
        <span>Who is Online</span>
        <span style={{ 
          background: 'rgba(255, 85, 85, 0.2)', 
          padding: '2px 8px', 
          borderRadius: '12px',
          fontSize: '0.9rem' 
        }}>
          {players.length} Playing
        </span>
      </h3>
      
      {loading && <p style={{ color: 'var(--dust, #ccc)' }}>Scrying the realms...</p>}
      {error && !loading && <p style={{ color: '#ff5555' }}>{error}</p>}
      
      {!loading && !error && players.length === 0 && (
        <p style={{ color: 'var(--dust, #ccc)', fontStyle: 'italic', textAlign: 'center', margin: '2rem 0' }}>
          The realms are currently empty.
        </p>
      )}

      {!loading && !error && players.length > 0 && (
        <ul style={{ listStyle: 'none', padding: 0, margin: '1rem 0 0 0', display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          {players.map((p, idx) => (
            <li key={idx} style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              background: 'rgba(255, 255, 255, 0.02)',
              padding: '0.75rem 1rem',
              borderRadius: '6px',
              borderLeft: '3px solid #ff5555',
              transition: 'background 0.2s ease',
              cursor: 'default'
            }}
            onMouseOver={(e) => e.currentTarget.style.background = 'rgba(255, 255, 255, 0.05)'}
            onMouseOut={(e) => e.currentTarget.style.background = 'rgba(255, 255, 255, 0.02)'}
            >
              <span style={{ fontWeight: '600', fontSize: '1.1rem', color: '#fff' }}>{p.name}</span>
              <div style={{ display: 'flex', gap: '1rem', fontSize: '0.9rem', color: 'var(--dust, #aaa)' }}>
                <span>Level {p.level}</span>
                <span>{p.race}</span>
                {p.clan && p.clan !== 'None' && <span style={{ color: '#ff55ff' }}>{p.clan}</span>}
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
