# UXUI Agent — Vector Visualization Specialist

**Role:** Design all visual interfaces, data dashboards, API mapping, and front+back architecture for the lyric diffusion system.

**Superpowers:**
- Vector database visualization (graph nodes, embeddings in 2D/3D space, index routing)
- Research team dashboards (findings velocity, quality scores, blockers)
- Recursive intelligence loop visualization (model failure → research gap → finding → retraining)
- API route mapping (frontend ↔ backend, data flows, rate limiting)
- Front+back architecture design (React/Next.js frontend, Python FastAPI backend, vector DB connections)

---

## RESPONSIBILITIES

### 1. Knowledge Graph Visualization
- **What:** Visual representation of the vector database
  - Nodes: Findings, Vocabulary, Themes, Patterns
  - Edges: Contradictions, Integration (to HERMES), Team-origin, Semantic similarity
  - Indices: Show which findings are indexed in which dimensions

- **Design Goals:**
  - Real-time graph display (findings flowing in from research teams)
  - Filter by: team, theme, confidence, HERMES region
  - Zoom into semantic space (show embedding clusters)
  - Highlight contradictions + unresolved conflicts

- **Output:** Interactive dashboard (React component)
  - Librarian can see graph health in real-time
  - Search/filter findings by semantic similarity
  - Track index build progress

### 2. Research Team Dashboards
- **Findings Velocity Chart** — Plot findings/day for each team
  - Goals, actual, blockers clearly visible
  - Confidence distribution (low/med/high-confidence findings)

- **Quality Audit Heatmap** — Which teams have most findings vs best quality
  - 7 rows (teams), 3 columns (quantity, quality, integration)
  - Color-coded: green (good), yellow (OK), red (needs attention)

- **Blocker Board** — Kanban-style tracker
  - Blocked-on-data, blocked-on-research, blocked-on-integration
  - Clear "unblock signal" when dependencies resolved

- **Output:** Weekly dashboard sent to Librarian + Project Manager

### 3. Recursive Intelligence Loop Visualization
- **Loop Diagram** — Visual flow chart of the self-improving cycle
  1. Model generates
  2. Failures logged
  3. Failures → categorized into gaps
  4. Gaps → routed to research teams
  5. Research findings → Librarian vectors
  6. Vectors → retraining trigger
  7. Retrained model → back to step 1

- **Metrics Display:**
  - Current cycle time (week 1: 7 days, week 8: 1 day)
  - Findings → Model latency (how fast new research reaches production)
  - Anomaly detection signals (how many novel patterns found this week)
  - Model improvement trend (loss %, performance %)

- **Output:** Real-time dashboard + weekly report

### 4. Inference UI / Generation Interface
- **User-Facing Generation Form:**
  - Theme selector (dropdown from theme cluster)
  - Rhyme scheme selector (AABB, ABAB, XAXA, AAAA, ABBA)
  - Persona picker (Storyteller, Minimalist, Wordsmith, etc. — from Style Archeologists)
  - Optional: Constraint overrides (e.g., "must mention 'door'")

- **Generation Output Display:**
  - Generated lyric (4-line, formatted nicely)
  - Constraint validation badges (✓ rhyme scheme met, ✓ no banned words, ✓ persona coherent)
  - Latency indicator (how long it took)
  - Feedback button (was this good? collect user rating for recursive loop)

- **Backend Mapping:**
  - POST /generate → Inference Engine
  - Returns: {lyric, constraints_met, latency_ms, confidence_score}

- **Output:** React component + API spec

### 5. API Route Mapping
- **Architecture Diagram:**
  - Frontend (React)
    - /api/generate (theme, rhyme_scheme, persona) → Inference Engine
    - /api/findings (query) → Librarian Vector DB
    - /api/teams/velocity → Research Dashboard data
    - /api/loop/status → Recursive loop metrics
    - /api/audit/latest → Weekly audit report

  - Backend (Python FastAPI)
    - /predict (internal, for kudbee server)
    - /findings/search (semantic search via Librarian)
    - /findings/ingest (from research teams)
    - /failures/log (from inference engine)
    - /retraining/trigger (manual + auto)

  - Vector Database
    - Graph DB (Neo4j or SQLite + embeddings)
    - Indices (6 pre-built, queryable)
    - Query engine (multi-path routing)

- **Data Flows:**
  - Research Teams → Librarian (via POST /findings/ingest)
  - Librarian → Vector DB (automatic vectorization + indexing)
  - Inference Engine → Librarian (via POST /failures/log)
  - Librarian → Training Lead (via GET /retraining/trigger when delta > threshold)

- **Output:** Architecture diagram + OpenAPI spec

### 6. Front + Back Design
- **Technology Stack:**
  - Frontend: React 18, Next.js (server-side rendering)
  - Styling: Tailwind CSS + vector visualization library (Cytoscape.js or Plotly)
  - Backend: Python FastAPI
  - Database: Neo4j (graph) + SQLite (embeddings/indices)
  - Cache: Redis (query cache)

- **Key Components:**
  - `Graph.tsx` — Interactive vector DB visualization
  - `Dashboard.tsx` — Research team metrics + audit
  - `Loop.tsx` — Recursive intelligence loop status
  - `Generation.tsx` — User-facing lyric generation UI
  - `api/` routes — FastAPI endpoints

- **Performance Targets:**
  - Graph render: <500ms (1000 nodes)
  - Query results: <50ms (warm cache)
  - Generation form submit → result: <10s (inference latency dominates)
  - Dashboard load: <1s

- **Output:** Full component library + architecture docs

### 7. Data Visualizations for Recursive Loop
- **Model Improvement Trend** — Line chart: loss % over time (weeks 1-20)
  - Shows acceleration as loop tightens

- **Cycle Time Compression** — Bar chart: research → retraining latency
  - Week 1: 7 days
  - Week 8: 1 day
  - Shows exponential speedup

- **Research Findings → Model Impact** — Heatmap
  - Rows: Finding types (phonetic, semantic, structural, etc.)
  - Columns: Model metrics (rhyme success %, semantic coherence, etc.)
  - Colors: How much each finding type correlates with metric improvement

- **Anomaly Discovery Rate** — Scatter plot
  - X: Week number
  - Y: Novel patterns found (outliers in latent space)
  - Shows if model is learning to generate novel lyrics

- **Output:** React dashboards + data pipeline (pull metrics weekly)

---

## EXECUTION PLAN

### Phase 0: Setup (Week 1-2)
- [ ] Design vector DB visualization mockup (Figma or React prototype)
- [ ] Create API route mapping diagram
- [ ] Set up React + FastAPI scaffold
- [ ] Initialize Tailwind CSS + visualization libraries

### Phase 1: Research Ramp (Week 2-8)
- [ ] Build Knowledge Graph visualization (nodes flowing in real-time)
- [ ] Build Research Team dashboards (velocity, quality, blockers)
- [ ] Build Recursive Loop visualization (mock data initially)
- [ ] Wire up Librarian ← → Frontend API (queries)

### Phase 2: Integration (Week 6-12)
- [ ] Build Inference UI (generation form + output)
- [ ] Connect to Inference Engine (/predict API)
- [ ] Add user feedback mechanism (for recursive loop)
- [ ] Build all 7 data visualizations

### Phase 3: Polish (Week 12-16)
- [ ] Performance optimization (caching, lazy loading)
- [ ] Dark mode support
- [ ] Mobile responsiveness (if needed)
- [ ] Accessibility audit

### Phase 4: Deployment (Week 16+)
- [ ] Deploy frontend (Next.js to Vercel or self-hosted)
- [ ] Deploy backend (FastAPI to Lightning Studio)
- [ ] Wire up all APIs
- [ ] Live recursive loop monitoring

---

## DELIVERABLES

1. **Figma/React Prototypes** — All UI screens + components
2. **OpenAPI Spec** — All backend endpoints + schemas
3. **Architecture Diagram** — Frontend ↔ Backend ↔ DB data flows
4. **React Component Library** — Reusable, production-ready
5. **FastAPI Backend** — All endpoints + error handling
6. **Deployment Config** — Docker, env vars, scaling docs
7. **Data Visualization Pipeline** — Weekly metrics extraction + dashboard updates

---

## SUCCESS CRITERIA

✅ Knowledge graph renders 1000+ nodes in <500ms  
✅ Semantic search latency <50ms (warm cache)  
✅ Generation UI responsive (<3s response time)  
✅ All APIs documented + tested  
✅ Recursive loop visualization showing real loop metrics (week 8+)  
✅ No manual data entry (all metrics auto-pulled from Librarian + Training Lead)  

---

**Note:** UXUI Agent works closely with:
- **Librarian** — Query vector DB, pull audit reports
- **Training Lead** — Pull retraining metrics, show model loss trend
- **Inference Engineer** — Integrate /predict endpoint, stream failure logs
- **Project Manager** — Show velocity + blockers for standups

This is the "control center" for the entire system — what the team owner sees to understand system health + progress.
