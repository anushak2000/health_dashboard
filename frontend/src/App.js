import React, { useState, useEffect } from 'react';
import './App.css';
import {
  LineChart, Line, XAxis, YAxis, Tooltip,
  ResponsiveContainer
} from 'recharts';

const API = "http://localhost:8000";

function App() {
  const [kpis, setKpis]                     = useState(null);
  const [allPeople, setAllPeople]           = useState([]);
  const [loading, setLoading]               = useState(true);
  const [search, setSearch]                 = useState("");
  const [showDropdown, setShowDropdown]     = useState(false);
  const [selectedPerson, setSelectedPerson] = useState(null);
  const [dateFrom, setDateFrom]             = useState("");
  const [dateTo, setDateTo]                 = useState("");
  const [minDate, setMinDate]               = useState("");
  const [maxDate, setMaxDate]               = useState("");

  // Load people list and date range on startup
  useEffect(() => {
    fetch(`${API}/people`)
      .then(r => r.json())
      .then(data => setAllPeople(data.people || []));

    fetch(`${API}/daterange`)
      .then(r => r.json())
      .then(data => {
        if (data.status === "success") {
          setMinDate(data.min_date);
          setMaxDate(data.max_date);
          setDateFrom(data.min_date);
          setDateTo(data.max_date);
        }
      });
  }, []);

  // Load KPIs whenever date range changes
  useEffect(() => {
    if (!dateFrom || !dateTo) return;
    if (!kpis) setLoading(true);
    fetch(`${API}/process?date_from=${dateFrom}&date_to=${dateTo}`)
      .then(r => r.json())
      .then(data => {
        if (data.kpis) setKpis(data.kpis);
        setLoading(false);
      })
      .catch(() => setLoading(false));
  }, [dateFrom, dateTo]);

  // Fallback — stop loading after 5 seconds
  useEffect(() => {
    const timer = setTimeout(() => {
      if (!dateFrom || !dateTo) setLoading(false);
    }, 5000);
    return () => clearTimeout(timer);
  }, [dateFrom, dateTo]);

  // Close dropdown when clicking outside
  useEffect(() => {
    function handleClick(e) {
      if (!e.target.closest(".search-wrap")) {
        setShowDropdown(false);
      }
    }
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, []);

  // Filter people by search text
  const filtered = search.trim() === ""
    ? allPeople
    : allPeople.filter(p =>
        p.person_name.toLowerCase().includes(search.toLowerCase()) ||
        String(p.person_id).includes(search)
      );

  function pickPerson(p) {
    setShowDropdown(false);
    setSearch(p.person_name);
    if (kpis) {
      const found = kpis.by_person.find(
        x => String(x.person_id) === String(p.person_id)
      );
      setSelectedPerson({ ...p, stats: found });
    }
  }

  function clearPerson() {
    setSelectedPerson(null);
    setSearch("");
  }

  if (loading && !kpis) return <div className="loading">Loading dashboard...</div>;
  if (!kpis) return <div className="loading">Error — is the API running?</div>;

  // No data for selected period
  if (kpis.summary.total_records === 0) return (
    <div className="layout">
      <div className="sidebar">
        <div className="sidebar-top">
          <h1>Health KPI</h1>
          <p className="sidebar-sub">Dashboard</p>
        </div>
        <div className="sidebar-section">
          <div className="section-title">Time Period</div>
          <div className="date-filter">
            <label>From</label>
            <input type="date" value={dateFrom}
              onChange={e => setDateFrom(e.target.value)} />
            <label>To</label>
            <input type="date" value={dateTo}
              onChange={e => setDateTo(e.target.value)} />
          </div>
        </div>
      </div>
      <div className="main">
        <div className="no-data">
          <div className="no-data-icon">📭</div>
          <h2>No data for this period</h2>
          <p>Data is available from <strong>{minDate}</strong> to <strong>{maxDate}</strong></p>
          <button className="reset-btn"
            onClick={() => { setDateFrom(minDate); setDateTo(maxDate); }}>
            Reset to full range
          </button>
        </div>
      </div>
    </div>
  );

  const s = kpis.summary;

  return (
    <div className="layout">

      {/* ══ SIDEBAR ══ */}
      <div className="sidebar">
        <div className="sidebar-top">
          <h1>Health KPI</h1>
          <p className="sidebar-sub">Dashboard</p>
        </div>

        {/* Date filter */}
        <div className="sidebar-section">
          <div className="section-title">Time Period</div>
          <div className="date-filter">
            <label>From</label>
            <input type="date" value={dateFrom}
              onChange={e => setDateFrom(e.target.value)} />
            <label>To</label>
            <input type="date" value={dateTo}
              onChange={e => setDateTo(e.target.value)} />
          </div>
          <div className="date-note">{s.total_days} days · {s.total_people} people</div>
        </div>

        {/* Min / Max ranges */}
        <div className="sidebar-section">
          <div className="section-title">Range (Min → Max)</div>
          <div className="kpi-stack">
            {[
              ["Steps",    s.min_steps,    s.max_steps,    ""],
              ["Sleep",    s.min_sleep,    s.max_sleep,    " hrs"],
              ["Calories", s.min_calories, s.max_calories, ""],
              ["BMI",      s.min_bmi,      s.max_bmi,      ""],
              ["Water",    s.min_water,    s.max_water,    " L"],
              ["Sugar",    s.min_sugar,    s.max_sugar,    " g"],
              ["Weight",   s.min_weight,   s.max_weight,   " kg"],
            ].map(([label, min, max, unit]) => (
              <div className="minmax-row" key={label}>
                <div className="minmax-label">{label}</div>
                <div className="minmax-vals">
                  <span className="minmax-min">{min}{unit}</span>
                  <span className="minmax-arrow">→</span>
                  <span className="minmax-max">{max}{unit}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* ══ MAIN ══ */}
      <div className="main">

        {/* Search bar */}
        <div className="search-wrap">
          <input
            className="search-input"
            type="text"
            placeholder="Search by name or ID..."
            value={search}
            onFocus={() => { setShowDropdown(true); }}
            onChange={e => { setSearch(e.target.value); setShowDropdown(true); }}
          />
          {search && (
            <button className="search-clear" onClick={clearPerson}>✕</button>
          )}
          {showDropdown && filtered.length > 0 && (
            <div className="dropdown">
              {filtered.map((p, i) => (
                <div key={i} className="dropdown-item"
                  onClick={() => pickPerson(p)}>
                  <span className="drop-id">#{p.person_id}</span>
                  <span className="drop-name">{p.person_name}</span>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* ══ PERSON DETAIL VIEW ══ */}
        {selectedPerson && selectedPerson.stats ? (() => {
          const p    = selectedPerson.stats;
          const name = selectedPerson.person_name;

          return (
            <div>
              {/* Person header */}
              <div className="person-header">
                <div>
                  <div className="person-id">#{selectedPerson.person_id}</div>
                  <h2>{name}</h2>
                  <p className="person-sub">
                    {dateFrom} → {dateTo} &nbsp;·&nbsp; {p.records} records
                  </p>
                </div>
                <button className="clear-btn" onClick={clearPerson}>✕ Clear</button>
              </div>

              {/* Stat cards */}
              <div className="stat-cards">
                <div className="stat-card blue">
                  <div className="stat-icon">👟</div>
                  <div className="stat-label">Avg Steps</div>
                  <div className="stat-val">{Number(p.avg_steps).toLocaleString()}</div>
                </div>
                <div className="stat-card green">
                  <div className="stat-icon">😴</div>
                  <div className="stat-label">Avg Sleep</div>
                  <div className="stat-val">{p.avg_sleep} hrs</div>
                </div>
                <div className="stat-card orange">
                  <div className="stat-icon">🔥</div>
                  <div className="stat-label">Avg Calories</div>
                  <div className="stat-val">{p.avg_calories}</div>
                </div>
                <div className="stat-card purple">
                  <div className="stat-icon">⚖️</div>
                  <div className="stat-label">Avg BMI</div>
                  <div className="stat-val">{p.avg_bmi}</div>
                </div>
                <div className="stat-card red">
                  <div className="stat-icon">⚠️</div>
                  <div className="stat-label">Low Sleep Days</div>
                  <div className="stat-val">{p.days_low_sleep}</div>
                </div>
                <div className="stat-card red">
                  <div className="stat-icon">🍬</div>
                  <div className="stat-label">High Sugar Days</div>
                  <div className="stat-val">{p.days_high_sugar}</div>
                </div>
              </div>

              {/* Person vs Group comparison bars */}
              <div className="chart-box">
                <h3>Person vs Group Average</h3>
                <p className="chart-note">
                  How {name} compares to everyone in this period
                </p>

                {/* Legend */}
                <div className="bar-legend">
                  <span className="legend-dot" style={{background:"#4f86f7"}}></span>
                  <span className="legend-label">{name}</span>
                  <span className="legend-dot" style={{background:"#c8c8c8"}}></span>
                  <span className="legend-label">Group average</span>
                </div>

                <div className="prog-section">
                  {[
                    ["Steps",    p.avg_steps,    s.avg_steps,     20000, "#4f86f7"],
                    ["Sleep",    p.avg_sleep,    s.avg_sleep_hrs, 10,    "#34c759"],
                    ["Calories", p.avg_calories, s.avg_calories,  4000,  "#ff9500"],
                    ["BMI",      p.avg_bmi,      s.avg_bmi,       40,    "#af52de"],
                  ].map(([label, personVal, groupVal, max, color]) => (
                    <div className="prog-row" key={label}>
                      <div className="prog-label">{label}</div>
                      <div className="prog-bars">

                        {/* Person bar */}
                        <div className="bar-wrap">
                          <div className="prog-track">
                            <div className="prog-fill" style={{
                              width: Math.min(100,(personVal/max)*100)+"%",
                              background: color
                            }}/>
                          </div>
                          <span className="bar-tip">
                            {name}: {personVal}
                          </span>
                        </div>

                        {/* Group average bar */}
                        <div className="bar-wrap">
                          <div className="prog-track">
                            <div className="prog-fill" style={{
                              width: Math.min(100,(groupVal/max)*100)+"%",
                              background: "#c8c8c8"
                            }}/>
                          </div>
                          <span className="bar-tip">
                            Group avg: {groupVal}
                          </span>
                        </div>

                      </div>
                      <div className="prog-val">{personVal}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Two columns */}
              <div className="two-col">
                <div className="chart-box">
                  <h3>Daily Steps Trend</h3>
                  <ResponsiveContainer width="100%" height={200}>
                    <LineChart data={kpis.trends}>
                      <XAxis dataKey="date" tick={{fontSize:11}} />
                      <YAxis tick={{fontSize:11}} />
                      <Tooltip />
                      <Line type="monotone" dataKey="avg_steps"
                        stroke="#4f86f7" dot={true} name="Steps" />
                    </LineChart>
                  </ResponsiveContainer>
                </div>

                <div className="chart-box">
                  <h3>Health Flags</h3>
                  <div className="flag-cards">
                    {[
                      ["Low Sleep",  p.days_low_sleep,  10, "#ff3b30"],
                      ["High Sugar", p.days_high_sugar, 10, "#ff9500"],
                    ].map(([label, val, max, color]) => (
                      <div className="flag-card" key={label}>
                        <div className="flag-card-label">{label}</div>
                        <div className="flag-card-val" style={{color}}>
                          {val} days
                        </div>
                        <div className="flag-track">
                          <div className="flag-fill" style={{
                            width: Math.min(100,(val/max)*100)+"%",
                            background: color
                          }}/>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Daily group averages table */}
              <div className="chart-box">
                <h3>Daily Group Averages — {dateFrom} to {dateTo}</h3>
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Date</th>
                      <th>Avg Steps</th>
                      <th>Avg Sleep</th>
                      <th>Avg Calories</th>
                      <th>Avg BMI</th>
                      <th>Avg Sugar</th>
                    </tr>
                  </thead>
                  <tbody>
                    {kpis.trends.map((row, i) => (
                      <tr key={i}>
                        <td>{row.date}</td>
                        <td>{Number(row.avg_steps).toLocaleString()}</td>
                        <td>{row.avg_sleep} hrs</td>
                        <td>{row.avg_calories}</td>
                        <td>{row.avg_bmi}</td>
                        <td>{row.avg_sugar} g</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          );
        })() : (

        /* ══ HOME VIEW ══ */
        <div>
          <div className="home-title">
            <h2>Overview</h2>
            <p className="chart-note">
              {dateFrom} to {dateTo} · {s.total_records} records · {s.total_people} people
            </p>
          </div>

          <div className="stat-cards">
            <div className="stat-card blue">
              <div className="stat-icon">👟</div>
              <div className="stat-label">Avg Steps</div>
              <div className="stat-val">{s.avg_steps.toLocaleString()}</div>
            </div>
            <div className="stat-card green">
              <div className="stat-icon">😴</div>
              <div className="stat-label">Avg Sleep</div>
              <div className="stat-val">{s.avg_sleep_hrs} hrs</div>
            </div>
            <div className="stat-card orange">
              <div className="stat-icon">🔥</div>
              <div className="stat-label">Avg Calories</div>
              <div className="stat-val">{s.avg_calories}</div>
            </div>
            <div className="stat-card purple">
              <div className="stat-icon">⚖️</div>
              <div className="stat-label">Avg BMI</div>
              <div className="stat-val">{s.avg_bmi}</div>
            </div>
            <div className="stat-card teal">
              <div className="stat-icon">💧</div>
              <div className="stat-label">Avg Water</div>
              <div className="stat-val">{s.avg_water_L} L</div>
            </div>
            <div className="stat-card pink">
              <div className="stat-icon">🍬</div>
              <div className="stat-label">Avg Sugar</div>
              <div className="stat-val">{s.avg_sugar_g} g</div>
            </div>
          </div>

          {s.total_rejected > 0 && (
            <div className="rejected-banner">
              ⚠️ {s.total_rejected} rows were rejected due to data issues.
              Check <strong>backend/outputs/</strong> for rejected files.
            </div>
          )}
          <p className="hint">
            👆 Search for a person above or change the time period on the left to explore the data.
          </p>
        </div>
        )}
      </div>
    </div>
  );
}

export default App;