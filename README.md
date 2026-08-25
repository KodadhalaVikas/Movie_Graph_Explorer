# Backend application by a Graph Cogno Database — Movie Connection Explorer

   **Live demo:** https://movie-graph-explorer-me6bzwyq4-vikas-b39d.vercel.app
   
   **API:** https://movie-graph-explorer-njth.onrender.com
   
   **Github Link:** https://github.com/KodadhalaVikas/Movie_Graph_Explorer.git
   
A full-stack web app that lets you explore movies through the web of actors,
directors and genres that connect them — built on **CognoDB** (a managed
graph database) with a **FastAPI** backend and a **React** frontend.

Search a movie → see its cast & crew → discover other movies that share an
actor with it (a 2-hop graph traversal) → trace a "six degrees of
separation"-style path between any two movies in the catalog (a
variable-length shortest-path query).

---

## 1. Why a graph database?

The core feature of this app — "how are these two movies connected through
people?" — is a graph question, not a table question.

- **Multi-hop relationship queries are natural in Cypher, painful in SQL.**
  "Movies that share an actor with movie X" is `Movie → Person → Movie`,
  a 2-hop pattern, expressed in Cypher as one `MATCH`. In a relational
  schema, cast is normally a `movie_id / person_id` bridge table, so the
  same question needs the bridge table joined to itself, deduplicated, and
  joined again to a genre bridge table — and that's just for a fixed 2 hops.
- **Variable-length paths are effectively unsupported in plain SQL.**
  "What's the shortest chain of shared actors/directors connecting *any*
  two movies?" has no fixed number of hops. Cypher expresses it in one line:
  `shortestPath((a)-[:ACTED_IN|DIRECTED*..8]-(b))`. The SQL equivalent
  needs a recursive CTE with a hardcoded max depth, and gets slower and
  uglier the more relationship types you allow.
- **The data is relationships first, attributes second.** Movies, people
  and genres are simple; what's interesting is the *shape* of how they
  connect. A graph database stores and indexes relationships as first-class
  citizens, so traversals stay fast as the dataset grows, instead of
  degrading with every extra join.


## 2. Data model Diagram

```
        (:Genre {name})
              ▲
              │ HAS_GENRE
              │
(:Person)───ACTED_IN {character}──▶(:Movie {id, title, year, rating, plot, color})
    │
    └────────DIRECTED───────────────────────▲
```

- **`(:Movie)`** — `id`, `title`, `year`, `rating`, `plot`, `color`
  (used for the poster-swatch UI)
- **`(:Person)`** — `id`, `name` (actors and directors are the same label —
  someone can both act and direct)
- **`(:Genre)`** — `name`
- **`[:ACTED_IN {character}]`** — Person → Movie, with the character name
  as a relationship property
- **`[:DIRECTED]`** — Person → Movie
- **`[:HAS_GENRE]`** — Movie → Genre

Seed dataset: 20 movies, 38 people, 41 `ACTED_IN` and 21 `DIRECTED`
relationships (`backend/seed/data.json`) — enough to demonstrate real
multi-hop connections (e.g. Christopher Nolan's and Quentin Tarantino's
filmographies overlap through shared actors).

## 3. The main queries, explained

All queries live in `backend/app/services/movie_service.py` and are always
called with parameters — never string-concatenated Cypher.

| Query | What it does | Why it matters |
|---|---|---|
| `search_movies` | Title search (0-hop) | Baseline lookup |
| `get_movie_detail` | Movie + cast + director + genres (1-hop) | Would be 3 joins in SQL |
| **`similar_movies`** | `Movie → Person → Movie`, ranked by shared genres (**2-hop**) | The headline "SQL finds this awkward" query — self-join through a bridge table twice, deduplicated, in one query |
| **`connection_path`** | `shortestPath()` between any two movies, up to 8 hops through `ACTED_IN`/`DIRECTED` | Variable-length path finding — no natural SQL equivalent without a recursive CTE and a hardcoded depth |
| `movie_neighborhood` | 1-hop graph neighborhood, shaped for visualization | Powers the UI's connection view |

## 4. Architecture

```
frontend/ (React + Vite)
   │  fetch() → JSON
   ▼
backend/ (FastAPI)
   ├── app/main.py        → app entrypoint, CORS
   ├── app/config.py      → reads env vars (pydantic-settings)
   ├── app/db.py           → Neo4j driver singleton, graceful error handling
   ├── app/routers/        → HTTP endpoints (movies, graph/meta)
   ├── app/services/       → all Cypher queries live here
   └── app/models/schemas.py → typed Pydantic response models
   │  Bolt (bolt+s://)
   ▼
CognoDB Cloud (managed graph database instance)
```

- **Separation of concerns:** routers only handle HTTP concerns (status
  codes, request validation); all Cypher lives in the service layer; `db.py`
  is the only place that touches the driver.
- **Config & secrets:** `backend/.env` (gitignored) holds `COGNODB_URI`,
  `COGNODB_USER`, `COGNODB_PASSWORD`. Nothing is hardcoded or committed —
  see `.env.example` for the required keys.
- **Error handling:** if CognoDB is unreachable, `db.py` raises a
  `GraphDatabaseUnavailable` exception, which every router catches and
  turns into a clean HTTP `503` with a human-readable message — the API
  never crashes with a raw driver traceback, and `/api/health` reports
  `"degraded"` so the frontend can show a clear banner instead of a blank
  screen.

## 5. Project structure

```
movie-graph-explorer/
├── backend/
│   ├── app/
│   │   ├── main.py, config.py, db.py
│   │   ├── routers/movies.py, graph.py
│   │   ├── services/movie_service.py
│   │   └── models/schemas.py
│   ├── seed/data.json, seed_data.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.jsx, App.css, main.jsx, index.css
│   │   ├── components/SearchBar.jsx, MovieCard.jsx, MovieDetail.jsx, ConnectionPath.jsx
│   │   └── api/client.js
│   ├── index.html, vite.config.js, package.json
│   └── .env.example
└── README.md
```

## 6. How to set up CognoDB Cloud

1. Go to **https://console.cognodb.com/signup** and create a free account
   (no credit card required).
2. From the console, create a **free `c0` instance** and pick a region —
   it provisions in under a minute.
3. Copy the connection URI (`bolt+s://<instance-id>.databases.cognodb.cloud`)
   and the generated password for the user `cognodb`. **The password is
   shown once** — save it immediately.

## 7. How to run the project locally

**Backend**
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then paste your CognoDB URI + password into .env
python -m seed.seed_data    # loads the seed dataset into CognoDB (safe to re-run)
uvicorn app.main:app --reload --port 8000
```
Visit `http://localhost:8000/docs` for interactive API docs (auto-generated
by FastAPI), or `http://localhost:8000/api/health` to confirm CognoDB is
reachable.

**Frontend** (in a second terminal)
```bash
cd frontend
npm install
cp .env.example .env        # defaults to http://localhost:8000, edit if needed
npm run dev
```
Visit `http://localhost:5173`.

## 8. How to use the app

1. Search or browse the movie grid on the left.
2. Click a movie to open its detail panel: plot, director, full cast.
3. Switch to **Similar titles** to run the 2-hop "shared actor" query.
4. Switch to **Trace a connection**, pick any other movie, and click
   **Trace connection** to run the variable-length shortest-path query and
   see the result rendered as a film-strip of the people and movies that
   link them.

## 9. Tech stack used

| Layer | Choice | Why |
|---|---|---|
| Database | CognoDB Cloud | Managed, free tier, speaks Bolt/Cypher — no infra to run |
| Backend | Python + FastAPI | Async, typed request/response models, auto-generated docs, clean separation of routers/services |
| DB driver | Official `neo4j` Python driver | CognoDB is Bolt/Cypher-compatible, so the standard driver works unmodified |
| Frontend | React 18 + Vite | Fast dev loop, component model suits an interactive graph-exploration UI |

---

Built a satisfy the CognoDB take-home assignment: a thoughtful graph data
model, parameterised multi-hop Cypher queries (including one relational
databases handle awkwardly), a functional and polished UI with loading/
empty/error states, and credentials read only from environment variables.


## 10.ScreenShots of the UI

**Home Page**

<img width="960" height="540" alt="Home" src="https://github.com/user-attachments/assets/8c536295-d61c-4b05-bf11-4eeecc371699" />

**Movie Details**

<img width="960" height="540" alt="Movie details" src="https://github.com/user-attachments/assets/014eecc6-bdda-422d-b4f2-07409a736a00" />

**Similar Titles**

<img width="960" height="540" alt="Similar titles" src="https://github.com/user-attachments/assets/dd803cfb-4bd1-43f8-8e71-cd771cbf85c1" />

**Connections**

<img width="960" height="540" alt="Connections" src="https://github.com/user-attachments/assets/864edc3f-391c-4316-9fa2-ddfcac1e68d9" />

**CognoDB Browser**

<img width="960" height="540" alt="CognoDB Browser" src="https://github.com/user-attachments/assets/90aaa2ab-3924-4578-ac45-ba643fe60ed3" />

**CognoDB Connection**

<img width="957" height="509" alt="CognoDB Connection" src="https://github.com/user-attachments/assets/4aef8c80-7ab0-44c9-b957-166522651ffa" />
