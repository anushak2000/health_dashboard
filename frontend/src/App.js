import React, { useState, useEffect } from 'react';
import './App.css';
import {
  LineChart, Line, XAxis, YAxis, Tooltip,
  BarChart, Bar, RadarChart, Radar,
  PolarGrid, PolarAngleAxis, ResponsiveContainer, Legend
} from 'recharts';

const API = "http://localhost:8000";

function App() {
  const [kpis, setKpis]                     = useState(null);
  const [allPeople, setAllPeople]           = useState([]);
  const [loading, setLoading]               = useState(true);
  const [search, setSearch]                 = useState("");
  const [showDropdown, setShowDropdown]     = useState(false);
  const [selectedPerson, setSelectedPerson] = useState(null);
  const [dateFrom, setDateFrom]             = useState("2026-04-01");
  const [dateTo, setDateTo]                 = useState("2026-04-10");

  // Load people list once on startup
  useEffect(() => {
    fetch(`${API}/people`)
      .then(r => r.json())
      .then(data => setAllPeople(data.people || []));
  }, []);

  // Load KPIs whenever date range changes
  useEffect(() => {
    setLoading(true);
    setSelectedPerson(null);
    fetch(`${API}/process?date_from=${dateFrom}&date_to=${dateTo}`)
      .then(r => r.json())
      .then(data => { setKpis(data.kpis); setLoading(false); })
      .catch(() => setLoading(false));
  }, [dateFrom, dateTo]);

  // Filter dropdown by search text
  const filtered = search.trim() === ""
    ? allPeople
    : allPeople.filter(p =>
        p.person_name.toLowerCase().includes(search.toLowerCase()) ||
        String(p.person_id).includes(search)
      );

  function pickPerson(p) {
    setSelectedPerson(p);
    setSearch(p.person_name);
    setShowDropdown(false);

    // Find this person's data from kpis
    if (kpis) {
      const found = kpis.by_person.find(x => String(x.person_id) === String(p.person_id));
      setSelectedPerson({ ...p, stats: found });
    }
  }

  function clearPerson() {
    setSelectedPerson(null);
    setSearch("");
  }

  if (loading) return <div className="loading">Loading dashboard...</div>;
  if (!kpis)   return <div className="loading">Error — is the API running?</div>;

  const s = kpis.summary;

  return (
    <div className="layout">

      {/* ══ SIDEBAR ══ */}
      <div className="sidebar">
        <div className="sidebar-top">
          <h1>Health KPI</h1>
          <p className="sidebar-sub">Dashboard</p>
        </div>

        {/* Date range filter */}
        <div className="sidebar-section">
          <div className="section-title">Time Period</div>
          <div className="date-filter">
            <label>From</label>
            <input type="date" value={dateFrom}
              min="2026-04-01" max="2026-04-10"
              onChange={e => setDateFrom(e.target.value)} />
            <label>To</label>
            <input type="date" value={dateTo}
              min="2026-04-01" max="2026-04-10"
              onChange={e => setDateTo(e.target.value)} />
          </div>
          <div className="date-note">{s.total_days} days · {s.total_people} people</div>
        </div>

        {/* Stacked KPIs */}
        <div className="sidebar-section">
          <div className="section-title">Averages</div>
          <div className="kpi-stack">
            {[
              ["Total Records", s.total_records],
              ["Total People",  s.total_people],
              ["Avg BMI",       s.avg_bmi],
              ["Avg Steps",     s.avg_steps.toLocaleString()],
              ["Avg Sleep",     s.avg_sleep_hrs + " hrs"],
              ["Avg Calories",  s.avg_calories],
              ["Avg Sugar",     s.avg_sugar_g + " g"],
              ["Avg Water",     s.avg_water_L + " L"],
            ].map(([label, val]) => (
              <div className="kpi-row" key={label}>
                <span className="kpi-label">{label}</span>
                <span className="kpi-val">{val}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Health flags */}
        <div className="sidebar-section">
          <div className="section-title">Health Flags</div>
          <div className="kpi-stack">
            {Object.entries(kpis.flags).map(([key, val]) => (
              <div className="kpi-row" key={key}>
                <span className="kpi-label">{key.replace(/_/g, " ")}</span>
                <span className="flag-val">{val}</span>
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
            onFocus={() => setShowDropdown(true)}
            onChange={e => { setSearch(e.target.value); setShowDropdown(true); setSelectedPerson(null); }}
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
          const p   = selectedPerson.stats;
          const name = selectedPerson.person_name;

          // Radar chart data for this person vs average
          const radarData = [
            { metric: "Steps",    person: p.avg_steps,    avg: s.avg_steps    },
            { metric: "Sleep",    person: p.avg_sleep * 1000,   avg: s.avg_sleep_hrs * 1000 },
            { metric: "Calories", person: p.avg_calories, avg: s.avg_calories },
            { metric: "BMI",      person: p.avg_bmi * 100,      avg: s.avg_bmi * 100       },
          ];

          // Progress bar helper
          const Bar2 = ({ label, value, max, color }) => (
            <div className="prog-row">
              <div className="prog-label">{label}</div>
              <div className="prog-track">
                <div className="prog-fill" style={{
                  width: Math.min(100, (value / max) * 100) + "%",
                  background: color
                }} />
              </div>
              <div className="prog-val">{value}</div>
            </div>
          );

          return (
            <div>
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

              {/* Progress bars vs group avg */}
              <div className="chart-box">
                <h3>Person vs Group Average</h3>
                <p className="chart-note">How {name} compares to everyone in this period</p>
                <div className="prog-section">
                  <div className="prog-header">
                    <span></span><span>Person</span><span style={{color:"#aaa"}}>Group avg</span>
                  </div>
                  <Bar2 label="Steps"    value={p.avg_steps}    max={20000}  color="#4f86f7" />
                  <div className="prog-avg-line" style={{marginLeft: Math.min(100,(s.avg_steps/20000)*100)+"%"}} />

                  <Bar2 label="Sleep"    value={p.avg_sleep}    max={10}     color="#34c759" />
                  <Bar2 label="Calories" value={p.avg_calories} max={4000}   color="#ff9500" />
                  <Bar2 label="BMI"      value={p.avg_bmi}      max={40}     color="#af52de" />
                </div>
              </div>

              {/* Two column: trend + flags */}
              <div className="two-col">
                <div className="chart-box">
                  <h3>Group Daily Steps Trend</h3>
                  <ResponsiveContainer width="100%" height={200}>
                    <LineChart data={kpis.trends}>
                      <XAxis dataKey="date" tick={{fontSize:11}} />
                      <YAxis tick={{fontSize:11}} />
                      <Tooltip />
                      <Line type="monotone" dataKey="avg_steps" stroke="#4f86f7" dot={true} name="Steps" />
                    </LineChart>
                  </ResponsiveContainer>
                </div>

                <div className="chart-box">
                  <h3>Health Flag Summary</h3>
                  <div className="flag-cards">
                    {[
                      ["Low Sleep",    p.days_low_sleep,  10, "#ff3b30"],
                      ["High Sugar",   p.days_high_sugar, 10, "#ff9500"],
                    ].map(([label, val, max, color]) => (
                      <div className="flag-card" key={label}>
                        <div className="flag-card-label">{label}</div>
                        <div className="flag-card-val" style={{color}}>{val} days</div>
                        <div className="flag-track">
                          <div className="flag-fill" style={{
                            width: Math.min(100,(val/max)*100)+"%",
                            background: color
                          }} />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Daily table */}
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

        /* ══ HOME VIEW — only summary stats for selected period ══ */
        <div>
          <div className="home-title">
            <h2>Overview</h2>
            <p className="chart-note">{dateFrom} to {dateTo} · {s.total_records} records · {s.total_people} people</p>
          </div>

          {/* Summary stat cards */}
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

          <p className="hint">👆 Search for a person above or change the time period on the left to explore the data.</p>
        </div>
        )}
      </div>
    </div>
  );
}

export default App;