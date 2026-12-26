export default function Mechanics() {
  return (
    <>
      <section className="hero" style={{ minHeight: '40vh', padding: '6rem 2rem 2rem' }}>
        <div className="hero-bg"></div>
        <div className="hero-content">
          <div className="hero-eyebrow">The Engine of the Night</div>
          <h1 className="hero-title">Systems & <span>Drama</span></h1>
          <p className="hero-subtitle">Mechanics of the Shadows</p>
        </div>
      </section>

      <section>
        <div className="section-label">Pillars of Haven</div>
        <h2 className="section-title">Core Systems</h2>
        <ul className="mechanics-list">
          <li>
            <strong>Tactical Engagement:</strong> A deeply customized d10 pulse-based combat system with a variety of offensive and defensive combat skills.
          </li>
          <li>
            <strong>Supernatural Arsenals:</strong> Wield devastating Vampire Disciplines, primal Garou Gifts, or reality-bending Mage Spheres of Magick to dominate your foes.
          </li>
          <li>
            <strong>Classless Progression:</strong> Build your character freely using a classless skill system based entirely on your character sheet. Spend earned points to upgrade Attributes, Abilities, and unlock new supernatural potentials.
          </li>
          <li>
            <strong>Remorting:</strong> Reach the pinnacle of power and choose to be reborn. Keep your skills and items while earning Freebies to permanently empower your character sheet.
          </li>
          <li>
            <strong>Player Housing & Domains:</strong> Claim your territory. Acquire personal havens, caerns, or chantries to serve as a base of operations.
          </li>
        </ul>
      </section>

      <div className="divider"><span className="divider-glyph">✦</span></div>

      <section>
        <div className="section-label">Living the Narrative</div>
        <h2 className="section-title">Roleplay Features</h2>
        <ul className="mechanics-list">
          <li>
            <strong>Automated RP Rewards:</strong> Meaningful interactions are recognized. You automatically earn experience and Quest Points simply by engaging in roleplay.
          </li>
          <li>
            <strong>Active PK Status:</strong> Choose to live dangerously. You have the option of toggling your status to Active, opening yourself up to Player Killing and heightened, lethal conflict.
          </li>
          <li>
            <strong>Player-Driven Politics:</strong> Rise through the ranks of your chosen Tribe, or become a clan Elder or Mage Mentor to wield power and influence. Roleplay is required for these leadership positions, and once attained, you become The Law.
          </li>
        </ul>
      </section>
    </>
  );
}
