from django.http import HttpResponse


def index(request):
    """Examiner Analysis Dashboard — React SPA served from Django."""
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Examiner Analysis — TriangleIP</title>
<link rel='stylesheet' href='/static/tip_design.css'>
<script crossorigin src="https://unpkg.com/react@18/umd/react.production.min.js"></script>
<script crossorigin src="https://unpkg.com/react-dom@18/umd/react-dom.production.min.js"></script>
<script src="https://unpkg.com/htm@3/dist/htm.umd.js"></script>
<style>
.tip-search-wrap{position:relative;max-width:480px;margin:0 auto}
.tip-search-input{width:100%;padding:10px 14px;font-size:15px;border:1px solid var(--tip-border,#d0d5dd);border-radius:8px;outline:none;font-family:inherit;box-sizing:border-box}
.tip-search-input:focus{border-color:var(--tip-primary);box-shadow:0 0 0 3px rgba(59,130,246,.15)}
.tip-dropdown{position:absolute;top:100%;left:0;right:0;background:#fff;border:1px solid var(--tip-border,#d0d5dd);border-radius:8px;max-height:240px;overflow-y:auto;z-index:100;box-shadow:0 8px 24px rgba(0,0,0,.12);margin-top:4px}
.tip-dropdown-item{padding:10px 14px;cursor:pointer;font-size:14px;border-bottom:1px solid #f0f0f0}
.tip-dropdown-item:last-child{border-bottom:none}
.tip-dropdown-item:hover{background:var(--tip-primary);color:#fff}
.tip-bar-row{display:flex;align-items:center;margin-bottom:10px}
.tip-bar-label{width:160px;font-size:13px;color:var(--tip-text-secondary,#666);text-align:right;padding-right:12px;flex-shrink:0}
.tip-bar-track{flex:1;display:flex;flex-direction:column;gap:3px}
.tip-bar-pair{display:flex;align-items:center;gap:6px}
.tip-bar-fill{height:22px;border-radius:4px;min-width:2px;display:flex;align-items:center;padding:0 8px;font-size:12px;color:#fff;font-weight:600;transition:width .4s ease}
.tip-bar-fill.allowed{background:var(--tip-primary)}
.tip-bar-fill.rejected{background:#f59e0b}
.tip-bar-value{font-size:12px;color:var(--tip-text-secondary,#666);min-width:36px}
.tip-placeholder{text-align:center;padding:80px 20px;color:var(--tip-text-secondary,#666)}
.tip-placeholder-icon{font-size:48px;margin-bottom:16px;opacity:.4}
.tip-loading{text-align:center;padding:40px;color:var(--tip-text-secondary,#666)}
.tip-spinner{display:inline-block;width:32px;height:32px;border:3px solid #e5e7eb;border-top-color:var(--tip-primary);border-radius:50%;animation:tip-spin .7s linear infinite;margin-bottom:12px}
@keyframes tip-spin{to{transform:rotate(360deg)}}
.tip-error-card{border-left:4px solid #ef4444;padding:16px 20px;background:#fef2f2;border-radius:8px;color:#991b1b;margin:16px 0}
.tip-chart-legend{display:flex;gap:20px;justify-content:center;margin-bottom:16px}
.tip-chart-legend-item{display:flex;align-items:center;gap:6px;font-size:13px;color:var(--tip-text-secondary,#666)}
.tip-chart-legend-dot{width:12px;height:12px;border-radius:3px}
.tip-contact-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px}
.tip-contact-item{display:flex;flex-direction:column;gap:2px}
.tip-contact-label{font-size:12px;color:var(--tip-text-secondary,#666);text-transform:uppercase;letter-spacing:.5px;font-weight:600}
.tip-contact-value{font-size:14px;color:var(--tip-text,#1a1a2e);font-weight:500}
</style>
</head>
<body>
<div id="root"></div>
<script>
const { useState, useEffect, useMemo, useRef, useCallback } = React;
const html = htm.bind(React.createElement);
const USER_REQUEST = "Build an Examiner Analysis dashboard. At the top, a search box labeled \\"Search Examiner\\" — as I type (minimum 2 characters), call the examiner suggest API and show a dropdown of matching names below the input. When I pick a name, hide the dropdown and load that examiner's data from two APIs: (1) the overview endpoint — show four stat cards: Total Applications, Grant Rate %, Average Pendency, and Average Office Actions; (2) the allowance-rate endpoint — a horizontal bar chart of allowed vs rejected counts per category (Interviews, Req for Cont. Exam., Appeals). Show a centered placeholder before any examiner is selected, a loading state while fetching, and an error card if a call fails. Use only real API data (never hard-coded), and include the standard Diagnostics panel.";

function App() {
  const [query, setQuery] = useState('');
  const [suggestions, setSuggestions] = useState([]);
  const [showDropdown, setShowDropdown] = useState(false);
  const [selectedExaminer, setSelectedExaminer] = useState(null);
  const [overview, setOverview] = useState(null);
  const [allowance, setAllowance] = useState(null);
  const [loading, setLoading] = useState(false);
  const [overviewError, setOverviewError] = useState(null);
  const [allowanceError, setAllowanceError] = useState(null);
  const [apiCalls, setApiCalls] = useState([]);
  const [inputParams, setInputParams] = useState([]);
  const [outputParams, setOutputParams] = useState([]);
  const [fieldMappings, setFieldMappings] = useState([]);
  const searchRef = useRef(null);
  const debounceRef = useRef(null);

  // Debounced suggest
  useEffect(() => {
    if (debounceRef.current) clearTimeout(debounceRef.current);
    if (query.length < 2) {
      setSuggestions([]);
      setShowDropdown(false);
      return;
    }
    debounceRef.current = setTimeout(async () => {
      try {
        const res = await fetch('/tip-api/v1/examiner/suggest?q=' + encodeURIComponent(query));
        const json = await res.json();
        if (json.status && json.data) {
          setSuggestions(json.data);
          setShowDropdown(true);
        } else {
          setSuggestions([]);
          setShowDropdown(false);
        }
      } catch (e) {
        setSuggestions([]);
        setShowDropdown(false);
      }
    }, 250);
    return () => { if (debounceRef.current) clearTimeout(debounceRef.current); };
  }, [query]);

  // Close dropdown on outside click
  useEffect(() => {
    function handleClick(e) {
      if (searchRef.current && !searchRef.current.contains(e.target)) {
        setShowDropdown(false);
      }
    }
    document.addEventListener('mousedown', handleClick);
    return () => document.removeEventListener('mousedown', handleClick);
  }, []);

  const selectExaminer = useCallback(async (name) => {
    setSelectedExaminer(name);
    setShowDropdown(false);
    setQuery(name);
    setLoading(true);
    setOverview(null);
    setAllowance(null);
    setOverviewError(null);
    setAllowanceError(null);
    setApiCalls([]);
    setInputParams([]);
    setOutputParams([]);
    setFieldMappings([]);

    const calls = [];
    const inParams = [];
    const outParams = [];
    const mappings = [];

    // Fetch overview
    try {
      const res = await fetch('/tip-api/v1/examiner/overview', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ examiner_name: name })
      });
      const json = await res.json();
      if (json.status && json.data && json.data.ex_rule) {
        setOverview(json.data.ex_rule);
        calls.push({ method: 'POST', path: '/tip-api/v1/examiner/overview' });
        inParams.push({ endpoint: 'overview', params: { examiner_name: name } });
        const p = json.data.ex_rule.profile || {};
        const oa = json.data.ex_rule.oa || {};
        const pend = json.data.ex_rule.pendency || {};
        outParams.push({
          endpoint: 'overview',
          fields: {
            'data.ex_rule.profile.name': p.name,
            'data.ex_rule.profile.experience': p.experience,
            'data.ex_rule.profile.gau': p.gau,
            'data.ex_rule.profile.total': p.total,
            'data.ex_rule.profile.granted': p.granted,
            'data.ex_rule.profile.app_range': p.app_range,
            'data.ex_rule.profile.grant_rate_text': p.grant_rate_text,
            'data.ex_rule.pendency.average': pend.average,
            'data.ex_rule.oa.average_oa': oa.average_oa
          }
        });
        mappings.push(
          { field: 'data.ex_rule.profile.name', ui: 'Contact Details - Name' },
          { field: 'data.ex_rule.profile.experience', ui: 'Contact Details - Experience' },
          { field: 'data.ex_rule.profile.gau', ui: 'Contact Details - Group Art Units' },
          { field: 'data.ex_rule.profile.total', ui: 'Contact Details - Total Applications' },
          { field: 'data.ex_rule.profile.granted', ui: 'Contact Details - Granted' },
          { field: 'data.ex_rule.profile.app_range', ui: 'Contact Details - Application Range' },
          { field: 'data.ex_rule.profile.total', ui: 'Total Applications card' },
          { field: 'data.ex_rule.profile.grant_rate_text', ui: 'Grant Rate % card' },
          { field: 'data.ex_rule.pendency.average', ui: 'Average Pendency card' },
          { field: 'data.ex_rule.oa.average_oa', ui: 'Average Office Actions card' }
        );
      } else {
        setOverviewError(json.message || 'Failed to load overview data');
      }
    } catch (e) {
      setOverviewError(e.message || 'Network error loading overview');
    }

    // Fetch allowance-rate
    try {
      const res = await fetch('/tip-api/v1/examiner/allowance-rate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ examiner_name: name })
      });
      const json = await res.json();
      if (json.status && json.data && json.data.ex_rule) {
        setAllowance(json.data.ex_rule);
        calls.push({ method: 'POST', path: '/tip-api/v1/examiner/allowance-rate' });
        inParams.push({ endpoint: 'allowance-rate', params: { examiner_name: name } });
        const a = json.data.ex_rule.allowance || {};
        const al = a.allowance || {};
        const ar = a.allowance_rej || {};
        outParams.push({
          endpoint: 'allowance-rate',
          fields: {
            'data.ex_rule.allowance.allowance.categories': al.categories,
            'data.ex_rule.allowance.allowance.series': al.series,
            'data.ex_rule.allowance.allowance.total': al.total,
            'data.ex_rule.allowance.allowance_rej.series': ar.series,
            'data.ex_rule.allowance.allowance_rej.total': ar.total
          }
        });
        mappings.push(
          { field: 'data.ex_rule.allowance.allowance.categories', ui: 'Bar chart category labels' },
          { field: 'data.ex_rule.allowance.allowance.series', ui: 'Bar chart allowed counts' },
          { field: 'data.ex_rule.allowance.allowance_rej.series', ui: 'Bar chart rejected counts' }
        );
      } else {
        setAllowanceError(json.message || 'Failed to load allowance data');
      }
    } catch (e) {
      setAllowanceError(e.message || 'Network error loading allowance rate');
    }

    setApiCalls(calls);
    setInputParams(inParams);
    setOutputParams(outParams);
    setFieldMappings(mappings);
    setLoading(false);
  }, []);

  // Compute bar chart max for scaling
  const barMax = useMemo(() => {
    if (!allowance) return 0;
    const al = (allowance.allowance || {}).series || [];
    const ar = (allowance.allowance_rej || {}).series || [];
    const allVals = [...al, ...ar];
    return Math.max(...allVals, 1);
  }, [allowance]);

  return html`
    <div className="tip-page">
      <h1 className="tip-page-title">Examiner Analysis</h1>

      <div className="tip-card" style=${{ marginBottom: '24px' }}>
        <label style=${{ display: 'block', fontWeight: 600, marginBottom: '8px', fontSize: '14px', color: 'var(--tip-text-secondary, #666)' }}>Search Examiner</label>
        <div className="tip-search-wrap" ref=${searchRef}>
          <input
            className="tip-search-input"
            type="text"
            placeholder="Type at least 2 characters to search..."
            value=${query}
            onInput=${(e) => { setQuery(e.target.value); if (selectedExaminer) setSelectedExaminer(null); }}
            onFocus=${() => { if (suggestions.length > 0) setShowDropdown(true); }}
          />
          ${showDropdown && suggestions.length > 0 && html`
            <div className="tip-dropdown">
              ${suggestions.map((s, i) => html`
                <div
                  key=${s.id || i}
                  className="tip-dropdown-item"
                  onClick=${() => selectExaminer(s.text)}
                >${s.text}</div>
              `)}
            </div>
          `}
        </div>
      </div>

      ${!selectedExaminer && !loading && html`
        <div className="tip-placeholder">
          <div className="tip-placeholder-icon">&#128269;</div>
          <p style=${{ fontSize: '18px', fontWeight: 600, marginBottom: '8px' }}>Select an Examiner</p>
          <p style=${{ fontSize: '14px' }}>Search for an examiner name above to view their analysis dashboard.</p>
        </div>
      `}

      ${loading && html`
        <div className="tip-loading">
          <div className="tip-spinner"></div>
          <p>Loading data for ${selectedExaminer}...</p>
        </div>
      `}

      ${!loading && selectedExaminer && html`
        <div>
          ${overviewError && html`<div className="tip-error-card"><strong>Overview Error:</strong> ${overviewError}</div>`}
          ${allowanceError && html`<div className="tip-error-card"><strong>Allowance Rate Error:</strong> ${allowanceError}</div>`}

          ${overview && html`
            <div style=${{ marginBottom: '24px' }}>
              <h2 style=${{ fontSize: '16px', fontWeight: 600, marginBottom: '12px', color: 'var(--tip-text-secondary, #666)' }}>
                ${overview.profile ? overview.profile.name : selectedExaminer}
              </h2>
              <div className="tip-stats-row">
                <div className="tip-card">
                  <div style=${{ fontSize: '12px', color: 'var(--tip-text-secondary, #666)', marginBottom: '4px' }}>Total Applications</div>
                  <div className="tip-card-value">${overview.profile ? (overview.profile.total || 0) : '-'}</div>
                </div>
                <div className="tip-card">
                  <div style=${{ fontSize: '12px', color: 'var(--tip-text-secondary, #666)', marginBottom: '4px' }}>Grant Rate</div>
                  <div className="tip-card-value">${overview.profile ? (overview.profile.grant_rate_text || '-') : '-'}%</div>
                </div>
                <div className="tip-card">
                  <div style=${{ fontSize: '12px', color: 'var(--tip-text-secondary, #666)', marginBottom: '4px' }}>Avg Pendency</div>
                  <div className="tip-card-value">${overview.pendency ? (overview.pendency.average || '-') : '-'}</div>
                </div>
                <div className="tip-card">
                  <div style=${{ fontSize: '12px', color: 'var(--tip-text-secondary, #666)', marginBottom: '4px' }}>Avg Office Actions</div>
                  <div className="tip-card-value">${overview.oa ? (overview.oa.average_oa || '-') : '-'}</div>
                </div>
              </div>
            </div>
          `}

          ${overview && overview.profile && html`
            <div className="tip-card" style=${{ padding: '20px', marginBottom: '24px' }}>
              <h3 style=${{ fontSize: '15px', fontWeight: 600, marginBottom: '16px' }}>Contact Details</h3>
              <div className="tip-contact-grid">
                <div className="tip-contact-item">
                  <span className="tip-contact-label">Name</span>
                  <span className="tip-contact-value">${overview.profile.name || '-'}</span>
                </div>
                <div className="tip-contact-item">
                  <span className="tip-contact-label">Experience</span>
                  <span className="tip-contact-value">${overview.profile.experience != null ? overview.profile.experience + ' Years' : '-'}</span>
                </div>
                <div className="tip-contact-item">
                  <span className="tip-contact-label">Group Art Units</span>
                  <span className="tip-contact-value">${overview.profile.gau || '-'}</span>
                </div>
                <div className="tip-contact-item">
                  <span className="tip-contact-label">Total Applications</span>
                  <span className="tip-contact-value">${overview.profile.total != null ? overview.profile.total : '-'}</span>
                </div>
                <div className="tip-contact-item">
                  <span className="tip-contact-label">Granted</span>
                  <span className="tip-contact-value">${overview.profile.granted != null ? overview.profile.granted : '-'}</span>
                </div>
                <div className="tip-contact-item">
                  <span className="tip-contact-label">Application Range</span>
                  <span className="tip-contact-value">${overview.profile.app_range || '-'}</span>
                </div>
              </div>
            </div>
          `}

          ${allowance && html`
            <div className="tip-card" style=${{ padding: '20px' }}>
              <h3 style=${{ fontSize: '15px', fontWeight: 600, marginBottom: '16px' }}>Allowance Rate by Category</h3>
              <div className="tip-chart-legend">
                <div className="tip-chart-legend-item">
                  <div className="tip-chart-legend-dot" style=${{ background: 'var(--tip-primary)' }}></div>
                  <span>Allowed (${(allowance.allowance || {}).total || 0})</span>
                </div>
                <div className="tip-chart-legend-item">
                  <div className="tip-chart-legend-dot" style=${{ background: '#f59e0b' }}></div>
                  <span>Rejected (${(allowance.allowance_rej || {}).total || 0})</span>
                </div>
              </div>
              ${((allowance.allowance || {}).categories || []).map((cat, i) => {
                const allowed = ((allowance.allowance || {}).series || [])[i] || 0;
                const rejected = ((allowance.allowance_rej || {}).series || [])[i] || 0;
                const allowedPct = barMax > 0 ? (allowed / barMax * 100) : 0;
                const rejectedPct = barMax > 0 ? (rejected / barMax * 100) : 0;
                return html`
                  <div className="tip-bar-row" key=${cat}>
                    <div className="tip-bar-label">${cat}</div>
                    <div className="tip-bar-track">
                      <div className="tip-bar-pair">
                        <div className="tip-bar-fill allowed" style=${{ width: allowedPct + '%' }}>${allowed > 0 ? allowed : ''}</div>
                        <div className="tip-bar-value">${allowed}</div>
                      </div>
                      <div className="tip-bar-pair">
                        <div className="tip-bar-fill rejected" style=${{ width: rejectedPct + '%' }}>${rejected > 0 ? rejected : ''}</div>
                        <div className="tip-bar-value">${rejected}</div>
                      </div>
                    </div>
                  </div>
                `;
              })}
            </div>
          `}
        </div>
      `}

      <div className="tip-card" style=${{ marginTop: '32px' }}>
        <details>
          <summary style=${{ cursor: 'pointer', fontWeight: 600, fontSize: '15px' }}>Diagnostics</summary>
          <div style=${{ marginTop: '16px' }}>
            <div className="tip-table-wrap">
              <table className="tip-table">
                <thead>
                  <tr>
                    <th>Item</th>
                    <th>Details</th>
                  </tr>
                </thead>
                <tbody>
                  <tr>
                    <td style=${{ fontWeight: 600, whiteSpace: 'nowrap' }}>Request</td>
                    <td style=${{ fontSize: '13px', wordBreak: 'break-word' }}>${USER_REQUEST}</td>
                  </tr>
                  <tr>
                    <td style=${{ fontWeight: 600 }}>API Calls</td>
                    <td>
                      ${apiCalls.length === 0 && html`<span style=${{ color: 'var(--tip-text-secondary, #666)' }}>No calls made yet</span>`}
                      ${apiCalls.map((c, i) => html`<div key=${i} style=${{ fontSize: '13px' }}>${c.method} ${c.path}</div>`)}
                    </td>
                  </tr>
                  <tr>
                    <td style=${{ fontWeight: 600 }}>Input Parameters</td>
                    <td>
                      ${inputParams.length === 0 && html`<span style=${{ color: 'var(--tip-text-secondary, #666)' }}>N/A</span>`}
                      ${inputParams.map((ip, i) => html`
                        <div key=${i} style=${{ fontSize: '13px', marginBottom: '4px' }}>
                          <strong>${ip.endpoint}:</strong> ${JSON.stringify(ip.params)}
                        </div>
                      `)}
                    </td>
                  </tr>
                  <tr>
                    <td style=${{ fontWeight: 600 }}>Output Parameters</td>
                    <td>
                      ${outputParams.length === 0 && html`<span style=${{ color: 'var(--tip-text-secondary, #666)' }}>N/A</span>`}
                      ${outputParams.map((op, i) => html`
                        <div key=${i} style=${{ fontSize: '13px', marginBottom: '8px' }}>
                          <strong>${op.endpoint}:</strong>
                          <div style=${{ paddingLeft: '12px' }}>
                            ${Object.entries(op.fields).map(([k, v]) => html`
                              <div key=${k}>${k}: <code>${JSON.stringify(v)}</code></div>
                            `)}
                          </div>
                        </div>
                      `)}
                    </td>
                  </tr>
                  <tr>
                    <td style=${{ fontWeight: 600 }}>Field Mapping</td>
                    <td>
                      ${fieldMappings.length === 0 && html`<span style=${{ color: 'var(--tip-text-secondary, #666)' }}>N/A</span>`}
                      ${fieldMappings.length > 0 && html`
                        <table className="tip-table" style=${{ fontSize: '13px' }}>
                          <thead>
                            <tr><th>Response Field</th><th>UI Element</th></tr>
                          </thead>
                          <tbody>
                            ${fieldMappings.map((fm, i) => html`
                              <tr key=${i}>
                                <td><code>${fm.field}</code></td>
                                <td>${fm.ui}</td>
                              </tr>
                            `)}
                          </tbody>
                        </table>
                      `}
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </details>
      </div>
    </div>
  `;
}

ReactDOM.createRoot(document.getElementById('root')).render(html`<${App} />`);
</script>
</body>
</html>"""
    return HttpResponse(html, content_type="text/html")
