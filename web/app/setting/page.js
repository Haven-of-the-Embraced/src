export default function Setting() {
  return (
    <>
      <section className="hero" style={{ minHeight: '40vh', padding: '6rem 2rem 2rem' }}>
        <div className="hero-bg"></div>
        <div className="hero-content">
          <div className="hero-eyebrow">A World of Darkness</div>
          <h1 className="hero-title">Theme & <span>Setting</span></h1>
          <p className="hero-subtitle">The Other Europe</p>
        </div>
      </section>

      <section>
        <div className="section-label">13th Century</div>
        <h2 className="section-title">The Dark Ages</h2>
        <div className="lore-stack">
          <div className="lore-text-full" style={{ textAlign: 'left' }}>
            <p style={{ marginBottom: '1.5rem' }}>
              Haven of the Embraced is set in the middle of the 13th century, following the official <strong>Vampire: The Dark Ages</strong> setting. It is a brutal, superstitious era where the mortal population is plagued by disease and supernatural predators, driving them to flock to the safety of the Church.
            </p>
            
            <h3 style={{ marginTop: '2rem' }}>A Vast and Treacherous World</h3>
            <p style={{ marginBottom: '1.5rem' }}>
              While all new characters begin their journey in <strong>Chester, England</strong>, this is only the beginning. The world is expansive, featuring numerous sprawling cities separated by veritable oceans of untamed wilderness. As you establish yourself, you can customize your hometown to respawn in other major cities. For the adventurous, ships remain docked at the ports, ready to take you far and wide across the continent.
            </p>

            <h3 style={{ marginTop: '2rem' }}>A Tapestry of Shadows</h3>
            <p style={{ marginBottom: '1.5rem' }}>
              The overarching theme of your story will depend heavily on your chosen path:
            </p>
            <ul className="mechanics-list" style={{ marginTop: '1rem', gap: '0.8rem' }}>
              <li><strong>Vampires</strong> exercise their dark social influence over decades and centuries, pulling the strings of mortal society from behind the veil.</li>
              <li><strong>Garou (Werewolves)</strong> are the fierce protectors of Gaia, fighting a losing battle to keep the wild places wild and free from the Wyrm's corruption.</li>
              <li><strong>Mages</strong> walk the spaces in between, bending the consensus of reality while carefully avoiding the deadly backlash of Paradox.</li>
            </ul>
          </div>
        </div>
      </section>
    </>
  );
}
