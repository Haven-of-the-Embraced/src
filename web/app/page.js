'use client';
import { useState } from 'react';
import WhoIsOnline from './components/WhoIsOnline';

export default function Home() {
  const [activeRace, setActiveRace] = useState('vampires');

  const racesData = {
    vampires: {
      name: 'Vampires',
      image: '/vampire.jpg',
      desc: 'Undead predators sustained by the blood of the living. They wage a secret war of politics and survival across the Dark Ages.',
      label: 'Available Clans',
      clans: 'Brujah · Gangrel · Malkavian · Nosferatu · Toreador · Tremere · Ventrue · Lasombra · Tzimisce · Assamite · Followers of Set · Cappadocian · Ravnos'
    },
    garou: {
      name: 'Garou',
      image: '/garou.jpg',
      desc: 'The fierce warriors of Gaia — werewolves fighting a losing battle against the apocalyptic forces of the Wyrm.',
      label: 'Available Tribes',
      clans: 'Black Furies · Bone Gnawers · Children of Gaia · Fianna · Get of Fenris · Red Talons · Shadow Lords · Silent Striders · Silver Fangs · Warders of Man'
    },
    mages: {
      name: 'Mages',
      image: '/mage.jpg',
      desc: 'Willworkers capable of altering reality itself, restricted only by Paradox and the consensus of humanity.',
      label: 'Available Traditions',
      clans: 'Akashic Brotherhood · Dreamspeakers · Euthanatos · Order of Hermes · Verbena'
    },
    ghouls: {
      name: 'Ghouls',
      image: '/ghoul.jpg',
      desc: 'Mortal bloodslaves fed the Vitae of a Vampire. They gain supernatural strength and longevity at the cost of utter servitude to their Domitor.',
      label: 'Starting Path',
      clans: 'Begin as a mortal servant, bound by blood to a vampire master. A dangerous, degrading existence between the living and the undead.'
    },
    humans: {
      name: 'Humans',
      image: '/human.jpg',
      desc: 'The seemingly fragile, yet numerous mortals of the world. From commoners to devout inquisitors, they endure in the shadows of monsters.',
      label: 'Starting Options',
      clans: 'You can begin your journey as either a Human or a Vampire during character creation. Through gameplay and interaction, mortals may discover the path to become a Garou, Mage, or Ghoul.'
    }
  };

  return (
    <>
      {/* Hero */}
      <section className="hero" id="home">
        <div className="hero-bg"></div>
        <div className="hero-content">
          <div className="hero-eyebrow">Classic World of Darkness · Dark Ages Setting · Modified ROM</div>
          <h1 className="hero-title">Haven of the <span>Embraced</span></h1>
          <p className="hero-subtitle">Embrace the Darkness</p>
          <p className="hero-description">
            Enter a world where ancient bloodlines, primal rage, and reality-bending magick
            collide in the shadow of medieval Europe. A living MUD with over 20 years of history.
          </p>
          <div className="hero-cta">
            <a className="btn-primary" href="/play">Play in Browser</a>
            <a className="btn-secondary" href="#connect">Connect Details</a>
          </div>
        </div>
      </section>

      {/* Divider */}
      <div className="divider"><span className="divider-glyph">✦</span></div>

      {/* About */}
      <section id="about">
        <div className="section-label">A Shadowed Legacy</div>
        <h2 className="section-title">Enter the Endless Night</h2>
        <div className="lore-stack">
          <div className="lore-text-full">
            <p>
              Haven of the Embraced is a text-based multi-user dungeon set in White Wolf
              Publishing's <strong>Classic World of Darkness</strong>, specifically the <strong>Dark Ages</strong> setting.
              For over 20 years, it has been continuously developed on a <strong>heavily modified
              ROM codebase</strong>, with deep original additions replacing stock systems to work
              within the <strong>D10 ruleset</strong>.
            </p>
            <p>
              The world is expansive, boasting close to <strong>10,000 linked rooms</strong>. Miles of
              European wilderness cross the map, connecting dark, treacherous cities and
              sprawling adventure zones. Every corner holds danger, intrigue, or both.
            </p>
            <p>
              Haven is <strong>RP-Encouraged</strong> — a blend of Hack & Slash and Roleplay mechanics.
              Storyteller-run events enrich the living narrative, and
              meaningful roleplay is rewarded with experience, <strong>Freebies</strong>, and unique items.
            </p>
          </div>
        </div>
      </section>

      {/* Divider */}
      <div className="divider"><span className="divider-glyph">✦</span></div>

      {/* Races */}
      <section id="races">
        <div className="section-label">Choose Your Path</div>
        <h2 className="section-title">Creatures of the Night</h2>
        
        <div className="races-tabs">
          {Object.keys(racesData).map((key) => (
            <button
              key={key}
              className={`race-tab-btn ${activeRace === key ? 'active' : ''}`}
              onClick={() => setActiveRace(key)}
            >
              {racesData[key].name}
            </button>
          ))}
        </div>

        <div className="races-showcase">
          <div className="race-row race-tab-content" key={activeRace}>
            <div className="race-media">
              <img src={racesData[activeRace].image} alt={racesData[activeRace].name} />
            </div>
            <div className="race-info">
              <div className="race-name">{racesData[activeRace].name}</div>
              <p className="race-description">{racesData[activeRace].desc}</p>
              <div className="race-clans-label">{racesData[activeRace].label}</div>
              <div className="race-clans">{racesData[activeRace].clans}</div>
            </div>
          </div>
        </div>
      </section>

      {/* Divider */}
      <div className="divider"><span className="divider-glyph">✦</span></div>

      <section id="metrics">
        <div className="metrics-row">
          <div className="metric-card">
            <div className="metric-icon">🏰</div>
            <div className="metric-value">~10,000</div>
            <div className="metric-label">Rooms</div>
            <div className="metric-desc">European wilderness & shadowy cities</div>
          </div>
          <div className="metric-card">
            <div className="metric-icon">⚙️</div>
            <div className="metric-value">Modified ROM</div>
            <div className="metric-label">Engine</div>
            <div className="metric-desc">Heavily customized codebase</div>
          </div>
          <div className="metric-card">
            <div className="metric-icon">🕰️</div>
            <div className="metric-value">20+</div>
            <div className="metric-label">Years Running</div>
            <div className="metric-desc">Continuous development & play</div>
          </div>
          <div className="metric-card">
            <div className="metric-icon">🩸</div>
            <div className="metric-value">Classless</div>
            <div className="metric-label">Progression</div>
            <div className="metric-desc">Level-based skills unlocked via your character sheet</div>
          </div>
        </div>
      </section>

      {/* Divider */}
      <div className="divider"><span className="divider-glyph">✦</span></div>

      {/* Who is Online Section */}
      <section id="who" style={{ display: 'flex', justifyContent: 'center', width: '100%', maxWidth: '800px', margin: '0 auto' }}>
        <div style={{ width: '100%' }}>
          <WhoIsOnline />
        </div>
      </section>

      {/* Divider */}
      <div className="divider"><span className="divider-glyph">✦</span></div>

      {/* Connect */}
      <section id="connect" className="connect-section">
        <div className="section-label">Enter the Night</div>
        <h2 className="section-title">How to Connect</h2>
        <div className="conn-box">
          <div>
            <div className="conn-label">Host</div>
            <div className="conn-value">havenmud.net</div>
          </div>
          <div>
            <div className="conn-label">Port</div>
            <div className="conn-value">2000</div>
          </div>
        </div>
        <div className="connect-instructions">
          <p>
            The easiest way to play is directly in your browser by clicking <strong><a href="/play">Play in Browser</a></strong>.
          </p>
          <p>
            Alternatively, connect using your favorite MUD client — <strong>MudForge</strong>,{' '}
            <strong>Mudlet</strong>, <strong>TinTin++</strong>, or any
            Telnet-compatible application. New to MUDs?{' '}
            <a href="https://discord.gg/s9W2RjB" target="_blank" rel="noopener noreferrer">
              Join our Discord
            </a>{' '}
            and we'll help you get started.
          </p>
        </div>
      </section>
    </>
  );
}
