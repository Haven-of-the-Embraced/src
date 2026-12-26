export default function GettingStarted() {
  return (
    <>
      <section className="hero" style={{ minHeight: '40vh', padding: '6rem 2rem 2rem' }}>
        <div className="hero-bg"></div>
        <div className="hero-content">
          <div className="hero-eyebrow">A Beginner's Guide</div>
          <h1 className="hero-title">Getting <span>Started</span></h1>
          <p className="hero-subtitle">Step into the Shadows</p>
        </div>
      </section>

      <section>
        <div className="section-label">First Steps</div>
        <h2 className="section-title">Joining the World</h2>
        
        <div className="lore-stack">
          <div className="lore-text-full" style={{ textAlign: 'left' }}>
            <h3>1. Download a Client</h3>
            <p style={{ marginBottom: '1.5rem' }}>
              While you can connect with any basic telnet application, we highly recommend using a dedicated MUD client to enhance your experience. <strong>MudForge</strong> is our recommended modern client, but <strong>Mudlet</strong> and <strong>TinTin++</strong> are also excellent choices for scripting and mapping.
            </p>

            <h3>2. Character Creation</h3>
            <p style={{ marginBottom: '1.5rem' }}>
              When you first log in and choose your name, you will be guided through a simple creation process:
            </p>
            <ul className="mechanics-list" style={{ marginTop: '0.5rem', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
              <li><strong>Naming & Password:</strong> Choose a realistic, roleplay-appropriate name (no pop-culture references or screennames).</li>
              <li><strong>Archetype Selection:</strong> You will be prompted to select from multiple creation archetypes to define your starting stats. Alternatively, you can choose "CUSTOM" to completely customize your character sheet once you're in-game.</li>
              <li><strong>Race Selection:</strong> You will be asked if you wish to start the game as a Vampire. If you choose yes, you can select from the core clans. If you choose no, you will start as a Human, leaving the door open to discover other supernatural paths (like Garou or Mage) through gameplay.</li>
            </ul>

            <h3>3. Basic Commands</h3>
            <ul className="mechanics-list" style={{ marginTop: '1rem', gap: '0.2rem' }}>
              <li><strong>look</strong>: Examine your current surroundings.</li>
              <li><strong>score</strong>: View your character's basic stats and condition.</li>
              <li><strong>charsheet</strong>: View your primary character sheet.</li>
              <li><strong>cs2</strong>: View the second page of your character sheet.</li>
              <li><strong>freebie</strong>: Spend your freebie points to increase stats.</li>
              <li><strong>OOC</strong>: Speak Out of Character to the global server.</li>
              <li><strong>OSAY</strong>: Speak Out of Character to those in your room.</li>
              <li><strong>help</strong>: Access the internal wiki for syntax or lore.</li>
              <li><strong>skillmap</strong>: View the tree of skills and their prerequisites.</li>
            </ul>

            <h3 style={{ marginTop: '2rem' }}>4. Progression & Remorting</h3>
            <p style={{ marginBottom: '1.5rem' }}>
              As you venture through the darkness and gain experience, you will unlock hundreds of unique combat maneuvers, spells, and racial powers by advancing your core stats. Each time you reach level 100, you can remort (prestige) and grow even stronger. New characters are also given the option of awakening as either a Garou or Mage upon their first remort.
            </p>
          </div>
        </div>
      </section>
    </>
  );
}
