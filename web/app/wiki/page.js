'use client';

import { useState, useEffect } from 'react';
import wikiData from './wikiData.json';

export default function Wiki() {
  const [searchQuery, setSearchQuery] = useState('');
  const [activeCategory, setActiveCategory] = useState(wikiData[0].name);
  const [activeGroup, setActiveGroup] = useState(wikiData[0].groups[0]);
  const [activeTabIdx, setActiveTabIdx] = useState(0);
  const [searchResults, setSearchResults] = useState([]);
  const [expandedCategories, setExpandedCategories] = useState({
    [wikiData[0].name]: true
  });

  // Toggle category expansion in sidebar
  const toggleCategory = (catName) => {
    setExpandedCategories(prev => ({
      ...prev,
      [catName]: !prev[catName]
    }));
  };

  // Reset tab index when active group changes
  useEffect(() => {
    setActiveTabIdx(0);
  }, [activeGroup]);

  // Handle Search
  useEffect(() => {
    if (!searchQuery.trim()) {
      setSearchResults([]);
      return;
    }

    const query = searchQuery.toLowerCase();
    const results = [];

    wikiData.forEach(category => {
      category.groups.forEach(group => {
        // Match group title or description
        const groupTitleMatch = group.title.toLowerCase().includes(query);
        const groupDescMatch = group.desc.toLowerCase().includes(query);

        if (groupTitleMatch || groupDescMatch) {
          results.push({
            type: 'group',
            categoryName: category.name,
            group: group,
            title: group.title,
            snippet: group.desc,
            tabIdx: 0
          });
        }

        // Match individual items (sub-helps)
        if (group.items) {
          group.items.forEach((item, idx) => {
            const itemTitleMatch = item.title.toLowerCase().includes(query);
            const contentClean = item.content ? item.content.replace(/<[^>]*>/g, '') : '';
            const contentIndex = contentClean.toLowerCase().indexOf(query);

            if (itemTitleMatch || contentIndex !== -1) {
              // Create a search snippet
              let snippet = '';
              if (contentIndex !== -1) {
                const start = Math.max(0, contentIndex - 40);
                const end = Math.min(contentClean.length, contentIndex + 80);
                snippet = '...' + contentClean.slice(start, end).trim() + '...';
              } else {
                snippet = contentClean.slice(0, 100).trim() + '...';
              }

              results.push({
                type: 'item',
                categoryName: category.name,
                group: group,
                title: `${group.title} ➔ ${item.title}`,
                snippet: snippet,
                tabIdx: idx
              });
            }
          });
        }
      });
    });

    setSearchResults(results.slice(0, 30)); // limit to 30 results
  }, [searchQuery]);

  const selectSearchResult = (result) => {
    setActiveCategory(result.categoryName);
    setExpandedCategories(prev => ({ ...prev, [result.categoryName]: true }));
    setActiveGroup(result.group);
    setActiveTabIdx(result.tabIdx);
    setSearchQuery('');
  };

  // Helper to strip markdown and metadata headers from the help content
  const formatHelpContent = (content) => {
    if (!content) return '';
    // Remove the leading "# Title" markdown header since we display it natively
    let formatted = content.replace(/^#\s+.*\n+/g, '');
    // Wrap in danger HTML
    return { __html: formatted };
  };

  return (
    <>
      <section className="hero" style={{ minHeight: '30vh', padding: '5rem 2rem 2rem' }}>
        <div className="hero-bg"></div>
        <div className="hero-content">
          <div className="hero-eyebrow">The Encyclopedia of Haven</div>
          <h1 className="hero-title" style={{ fontSize: '3.5rem' }}>MUD <span>Wiki & Help</span></h1>
        </div>
      </section>

      <section className="wiki-container">
        {/* Wiki Sidebar */}
        <aside className="wiki-sidebar">
          <div className="wiki-search-box">
            <input
              type="text"
              placeholder="Search help files..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="wiki-search-input"
            />
            {searchQuery && (
              <button onClick={() => setSearchQuery('')} className="wiki-search-clear">✕</button>
            )}
          </div>

          {/* Search Results Overlay */}
          {searchQuery && (
            <div className="wiki-search-results">
              {searchResults.length === 0 ? (
                <div className="wiki-search-no-results">No matches found for "{searchQuery}"</div>
              ) : (
                searchResults.map((result, idx) => (
                  <div
                    key={idx}
                    className="wiki-search-result-item"
                    onClick={() => selectSearchResult(result)}
                  >
                    <div className="result-title">{result.title}</div>
                    <div className="result-snippet">{result.snippet}</div>
                  </div>
                ))
              )}
            </div>
          )}

          {/* Category List */}
          <div className="wiki-nav">
            {wikiData.map((category, catIdx) => (
              <div key={catIdx} className="wiki-nav-category-group">
                <div
                  className={`wiki-nav-category-header ${expandedCategories[category.name] ? 'expanded' : ''}`}
                  onClick={() => toggleCategory(category.name)}
                >
                  <span className="category-arrow">✦</span>
                  <span className="category-title">{category.name}</span>
                </div>

                {expandedCategories[category.name] && (
                  <ul className="wiki-nav-groups-list">
                    {category.groups.map((group, grpIdx) => (
                      <li key={grpIdx}>
                        <button
                          className={`wiki-nav-group-btn ${activeGroup.id === group.id ? 'active' : ''}`}
                          onClick={() => {
                            setActiveCategory(category.name);
                            setActiveGroup(group);
                          }}
                        >
                          {group.title}
                        </button>
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            ))}
          </div>
        </aside>

        {/* Wiki Content Area */}
        <main className="wiki-content">
          <div className="wiki-content-header">
            <div className="wiki-breadcrumbs">
              {activeCategory} ➔ {activeGroup.title}
            </div>
            <h2 className="wiki-group-title">{activeGroup.title}</h2>
            {activeGroup.desc && <p className="wiki-group-desc">{activeGroup.desc}</p>}
          </div>

          {/* Render Tabs if layout is 'tabs' */}
          {activeGroup.type === 'tabs' && activeGroup.items && (
            <div className="wiki-tabs-container">
              <div className="wiki-tabs-list">
                {activeGroup.items.map((item, idx) => (
                  <button
                    key={idx}
                    className={`wiki-tab-btn ${activeTabIdx === idx ? 'active' : ''}`}
                    onClick={() => setActiveTabIdx(idx)}
                  >
                    {item.title}
                  </button>
                ))}
              </div>
              <div className="wiki-tab-content">
                <div
                  className="mud-pre-container"
                  dangerouslySetInnerHTML={formatHelpContent(activeGroup.items[activeTabIdx]?.content)}
                />
              </div>
            </div>
          )}

          {/* Render Sections if layout is 'sections' */}
          {activeGroup.type === 'sections' && activeGroup.items && (
            <div className="wiki-sections-container">
              {activeGroup.items.map((item, idx) => (
                <div key={idx} className="wiki-section-panel" id={`section-${idx}`}>
                  <h3 className="wiki-section-panel-title">{item.title}</h3>
                  <div
                    className="mud-pre-container"
                    dangerouslySetInnerHTML={formatHelpContent(item.content)}
                  />
                </div>
              ))}
            </div>
          )}

          {/* Fallback if no items */}
          {(!activeGroup.items || activeGroup.items.length === 0) && (
            <div className="wiki-empty-content">
              <p>No content available for this entry.</p>
            </div>
          )}
        </main>
      </section>

      {/* Styled JSX/CSS just for the Wiki */}
      <style jsx global>{`
        .wiki-container {
          display: grid;
          grid-template-columns: 320px 1fr;
          min-height: 70vh;
          border-top: 1px solid var(--grave);
          background: var(--crypt);
          max-width: 1600px;
          width: 100%;
          padding: 0;
        }

        .wiki-sidebar {
          border-right: 1px solid var(--grave);
          background: rgba(8,6,10,0.5);
          padding: 1.5rem;
          position: relative;
          max-height: 80vh;
          overflow-y: auto;
        }

        .wiki-sidebar::-webkit-scrollbar {
          width: 6px;
        }
        .wiki-sidebar::-webkit-scrollbar-track {
          background: transparent;
        }
        .wiki-sidebar::-webkit-scrollbar-thumb {
          background: var(--grave);
          border-radius: 3px;
        }

        .wiki-search-box {
          position: relative;
          margin-bottom: 1.5rem;
        }

        .wiki-search-input {
          width: 100%;
          padding: 0.75rem 2rem 0.75rem 1rem;
          background: var(--void);
          border: 1px solid var(--grave);
          border-radius: 4px;
          color: var(--bright);
          font-family: var(--font-mono);
          font-size: 0.9rem;
          transition: border-color 0.2s;
        }

        .wiki-search-input:focus {
          outline: none;
          border-color: var(--dust);
        }

        .wiki-search-clear {
          position: absolute;
          right: 0.75rem;
          top: 50%;
          transform: translateY(-50%);
          background: none;
          border: none;
          color: var(--dust);
          cursor: pointer;
          font-size: 0.8rem;
        }

        .wiki-search-clear:hover {
          color: var(--bright);
        }

        .wiki-search-results {
          position: absolute;
          top: 3.5rem;
          left: 1.5rem;
          right: 1.5rem;
          background: var(--void);
          border: 1px solid var(--grave);
          border-radius: 4px;
          z-index: 50;
          max-height: 400px;
          overflow-y: auto;
          box-shadow: 0 8px 24px rgba(0,0,0,0.9);
        }

        .wiki-search-result-item {
          padding: 0.75rem 1rem;
          border-bottom: 1px solid var(--grave);
          cursor: pointer;
          transition: background-color 0.2s;
        }

        .wiki-search-result-item:hover {
          background: var(--ash);
        }

        .wiki-search-result-item:last-child {
          border-bottom: none;
        }

        .wiki-search-result-item .result-title {
          font-family: var(--font-mono);
          color: var(--ember);
          font-size: 0.85rem;
          margin-bottom: 0.25rem;
        }

        .wiki-search-result-item .result-snippet {
          color: var(--dust);
          font-size: 0.75rem;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }

        .wiki-search-no-results {
          padding: 1rem;
          color: var(--dust);
          font-size: 0.85rem;
          text-align: center;
        }

        .wiki-nav {
          display: flex;
          flex-direction: column;
          gap: 1rem;
        }

        .wiki-nav-category-header {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          cursor: pointer;
          padding: 0.5rem 0;
          color: var(--bright);
          transition: color 0.2s;
        }

        .wiki-nav-category-header:hover {
          color: var(--ember);
        }

        .category-arrow {
          font-size: 0.7rem;
          color: var(--dust);
          transition: transform 0.2s;
        }

        .wiki-nav-category-header.expanded .category-arrow {
          transform: rotate(45deg);
          color: var(--ember);
        }

        .category-title {
          font-family: var(--font-display);
          font-size: 1.1rem;
          letter-spacing: 0.05em;
        }

        .wiki-nav-groups-list {
          list-style: none;
          margin-left: 1rem;
          padding-left: 0.5rem;
          border-left: 1px solid var(--grave);
          display: flex;
          flex-direction: column;
          gap: 0.4rem;
          margin-top: 0.25rem;
        }

        .wiki-nav-group-btn {
          width: 100%;
          text-align: left;
          background: none;
          border: none;
          color: var(--bone);
          font-family: var(--font-mono);
          font-size: 0.85rem;
          padding: 0.25rem 0.5rem;
          cursor: pointer;
          border-radius: 3px;
          transition: all 0.2s;
        }

        .wiki-nav-group-btn:hover {
          color: var(--bright);
          background: var(--ash);
          padding-left: 0.75rem;
        }

        .wiki-nav-group-btn.active {
          color: var(--void);
          background: var(--ember);
          font-weight: bold;
        }

        .wiki-content {
          padding: 3rem;
          max-height: 80vh;
          overflow-y: auto;
        }

        .wiki-content::-webkit-scrollbar {
          width: 8px;
        }
        .wiki-content::-webkit-scrollbar-track {
          background: transparent;
        }
        .wiki-content::-webkit-scrollbar-thumb {
          background: var(--grave);
          border-radius: 4px;
        }

        .wiki-content-header {
          margin-bottom: 2.5rem;
          border-bottom: 1px solid var(--grave);
          padding-bottom: 1.5rem;
        }

        .wiki-breadcrumbs {
          font-family: var(--font-mono);
          font-size: 0.75rem;
          color: var(--dust);
          text-transform: uppercase;
          letter-spacing: 0.1em;
          margin-bottom: 0.5rem;
        }

        .wiki-group-title {
          font-size: 2.5rem;
          margin-bottom: 0.5rem;
        }

        .wiki-group-desc {
          color: var(--dust);
          font-style: italic;
          font-size: 1rem;
        }

        /* Tabs Layout */
        .wiki-tabs-list {
          display: flex;
          flex-wrap: wrap;
          gap: 0.5rem;
          margin-bottom: 1.5rem;
          border-bottom: 1px solid var(--grave);
          padding-bottom: 0.5rem;
        }

        .wiki-tab-btn {
          background: var(--void);
          border: 1px solid var(--grave);
          color: var(--bone);
          font-family: var(--font-mono);
          font-size: 0.85rem;
          padding: 0.5rem 1rem;
          cursor: pointer;
          border-radius: 4px;
          transition: all 0.2s;
        }

        .wiki-tab-btn:hover {
          border-color: var(--dust);
          color: var(--bright);
        }

        .wiki-tab-btn.active {
          background: var(--blood);
          border-color: var(--pallor);
          color: var(--bright);
          box-shadow: 0 0 10px rgba(96,101,112,0.2);
        }

        /* Section Layout */
        .wiki-sections-container {
          display: flex;
          flex-direction: column;
          gap: 3rem;
        }

        .wiki-section-panel {
          border: 1px solid var(--grave);
          background: rgba(30,26,40,0.2);
          border-radius: 6px;
          padding: 1.5rem;
        }

        .wiki-section-panel-title {
          font-size: 1.6rem;
          margin-bottom: 1rem;
          border-bottom: 1px solid var(--grave);
          padding-bottom: 0.5rem;
          color: var(--ember);
        }

        /* MUD Help Terminal Styling */
        .mud-pre-container {
          background: #040206;
          border: 1px solid #14101a;
          border-radius: 4px;
          padding: 1.2rem;
          overflow-x: auto;
          box-shadow: inset 0 2px 8px rgba(0,0,0,0.9);
        }

        .mud-pre-container pre {
          font-family: var(--font-mono);
          font-size: 0.9rem;
          line-height: 1.5;
          color: #a69f94;
          white-space: pre-wrap;
          word-break: break-all;
        }

        @media (max-width: 1024px) {
          .wiki-container {
            grid-template-columns: 1fr;
          }
          .wiki-sidebar {
            max-height: 40vh;
            border-right: none;
            border-bottom: 1px solid var(--grave);
          }
          .wiki-content {
            padding: 1.5rem;
            max-height: none;
          }
        }
      `}</style>
    </>
  );
}
