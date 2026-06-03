# 知识星图 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rebuild the knowledge star map platform with a minimal modern UI (warm white + dark green theme), 3D relationship graph homepage, user authentication, 5-level mastery bookmarks, arXiv paper scraping, and enhanced filters.

**Architecture:** FastAPI backend with JWT auth, MySQL database (7 tables), WebSocket real-time push, APScheduler for arXiv scraping. Vue3 frontend with Vite, Pinia stores, Three.js 3D graph, ECharts charts, left icon navigation layout.

**Tech Stack:** Vue 3.4, Vite 5, Element Plus 2.14, Pinia 2, Vue Router 4, Three.js 0.170, ECharts 5.5, Axios, mitt, FastAPI, SQLAlchemy, PyMySQL, APScheduler, JWT (PyJWT), feedparser, httpx

---

### Task 1: Backend — Database Schema Update

**Files:**
- Create: `fast_api/app/models/user.py`
- Modify: `fast_api/app/models/__init__.py`
- Modify: `fast_api/app/models/bookmark.py`
- Create: `fast_api/app/models/paper_relation.py`

- [ ] **Step 1: Add User model**

```python
# fast_api/app/models/user.py
from sqlalchemy import Column, Integer, String, DateTime, func
from ..database import Base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(100), nullable=False, unique=True)
    email = Column(String(200), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
```

- [ ] **Step 2: Update Bookmark model with mastery fields**

```python
# fast_api/app/models/bookmark.py — replace entire file
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum as SAEnum, func
from ..database import Base

class Bookmark(Base):
    __tablename__ = 'bookmarks'
    id = Column(Integer, primary_key=True, autoincrement=True)
    paper_id = Column(Integer, ForeignKey('papers.id', ondelete='CASCADE'), nullable=False)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    mastery_level = Column(SAEnum('unread', 'reading', 'understanding', 'mastered', 'applied'), default='unread')
    progress = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
```

- [ ] **Step 3: Add PaperRelation model**

```python
# fast_api/app/models/paper_relation.py
from sqlalchemy import Column, Integer, String, ForeignKey, Enum as SAEnum
from ..database import Base

class PaperRelation(Base):
    __tablename__ = 'paper_relations'
    id = Column(Integer, primary_key=True, autoincrement=True)
    source_paper_id = Column(Integer, ForeignKey('papers.id', ondelete='CASCADE'), nullable=False)
    target_paper_id = Column(Integer, ForeignKey('papers.id', ondelete='CASCADE'), nullable=False)
    relation_type = Column(SAEnum('citation', 'co_citation', 'shared_keywords', 'shared_authors'), nullable=False)
    strength = Column(Integer, default=1)
```

- [ ] **Step 4: Update models `__init__.py`**

```python
# fast_api/app/models/__init__.py
from .paper import Paper, DISCIPLINES
from .bookmark import Bookmark
from .note import ReadingNote
from .knowledge import ConceptNode, ConceptRelation
from .user import User
from .paper_relation import PaperRelation
```

- [ ] **Step 5: Recreate database tables**

Run: `python -m app.seed`

---

### Task 2: Backend — JWT Authentication

**Files:**
- Create: `fast_api/app/auth.py`
- Modify: `fast_api/app/schemas/__init__.py`
- Create: `fast_api/app/schemas/auth.py`
- Create: `fast_api/app/routers/auth.py`
- Modify: `fast_api/app/main.py`
- Modify: `fast_api/app/config.py`

- [ ] **Step 1: Add JWT secret to config**

```python
# fast_api/app/config.py — add at end
JWT_SECRET = "knowledge-star-map-secret-key-2024"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24
```

- [ ] **Step 2: Create auth utilities**

```python
# fast_api/app/auth.py
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from .config import JWT_SECRET, JWT_ALGORITHM, JWT_EXPIRATION_HOURS
from .database import get_db
from .models import User

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
security = HTTPBearer(auto_error=False)

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_token(user_id: int) -> str:
    expire = datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)
    return jwt.encode({'sub': str(user_id), 'exp': expire}, JWT_SECRET, algorithm=JWT_ALGORITHM)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User | None:
    if credentials is None:
        return None
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = int(payload.get('sub'))
        return db.query(User).filter(User.id == user_id).first()
    except (JWTError, ValueError):
        return None

def require_user(user: User | None = Depends(get_current_user)) -> User:
    if user is None:
        raise HTTPException(status_code=401, detail='Authentication required')
    return user
```

- [ ] **Step 3: Create auth schemas**

```python
# fast_api/app/schemas/auth.py
from pydantic import BaseModel, EmailStr, Field

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=2, max_length=100)
    email: str = Field(..., max_length=200)
    password: str = Field(..., min_length=6, max_length=100)

class LoginRequest(BaseModel):
    email: str = Field(..., max_length=200)
    password: str = Field(..., max_length=100)

class AuthResponse(BaseModel):
    token: str
    user: dict
```

- [ ] **Step 4: Create auth router**

```python
# fast_api/app/routers/auth.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import User
from ..schemas.auth import RegisterRequest, LoginRequest, AuthResponse
from ..auth import hash_password, verify_password, create_token

router = APIRouter(prefix='/api/v1/auth', tags=['Auth'])

@router.post('/register', response_model=AuthResponse, status_code=201)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail='Email already registered')
    if db.query(User).filter(User.username == data.username).first():
        raise HTTPException(status_code=400, detail='Username already taken')
    user = User(username=data.username, email=data.email, password_hash=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_token(user.id)
    return {'token': token, 'user': {'id': user.id, 'username': user.username, 'email': user.email}}

@router.post('/login', response_model=AuthResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail='Invalid email or password')
    token = create_token(user.id)
    return {'token': token, 'user': {'id': user.id, 'username': user.username, 'email': user.email}}
```

- [ ] **Step 5: Register auth router in main.py**

```python
# fast_api/app/main.py — add import and router registration
from .routers import auth
app.include_router(auth.router)
```

- [ ] **Step 6: Add bcrypt and python-jose to requirements**

```bash
echo "python-jose[cryptography]>=3.3.0" >> fast_api/requirements.txt
echo "passlib[bcrypt]>=1.7.4" >> fast_api/requirements.txt
pip install python-jose[cryptography] passlib[bcrypt]
```

- [ ] **Step 7: Commit**

```bash
git add fast_api/
git commit -m "feat: add JWT authentication (User model, login/register)"
```

---

### Task 3: Backend — Update Personal API with Mastery

**Files:**
- Modify: `fast_api/app/routers/personal.py`
- Modify: `fast_api/app/schemas/bookmark.py`

- [ ] **Step 1: Update bookmark schemas**

```python
# fast_api/app/schemas/bookmark.py — replace with:
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

class BookmarkCreate(BaseModel):
    paper_id: int
    mastery_level: str = 'unread'

class BookmarkUpdate(BaseModel):
    mastery_level: Optional[str] = None
    progress: Optional[int] = Field(None, ge=0, le=100)

class BookmarkResponse(BaseModel):
    id: int
    paper_id: int
    user_id: int
    mastery_level: str
    progress: int
    created_at: datetime
    updated_at: datetime
    model_config = {'from_attributes': True}
```

- [ ] **Step 2: Update personal router to use auth and mastery**

Replace the personal router to use `require_user` dependency, filter by `user_id`, and support mastery level updates. Key changes:
- All endpoints use `Depends(require_user)` 
- Bookmarks filtered by `user_id`
- `PUT /personal/bookmarks/{id}` accepts mastery_level and progress updates
- Notes filtered by `user_id`
- Papers filtered by `user_id`

- [ ] **Step 3: Commit**

```bash
git add fast_api/app/routers/personal.py fast_api/app/schemas/bookmark.py
git commit -m "feat: add mastery levels to bookmarks, enforce auth on personal API"
```

---

### Task 4: Backend — Graph + Stats with Filters

**Files:**
- Create: `fast_api/app/routers/graph.py`
- Modify: `fast_api/app/routers/stats.py`
- Modify: `fast_api/app/services/stats_service.py`
- Modify: `fast_api/app/main.py`

- [ ] **Step 1: Create graph endpoint**

```python
# fast_api/app/routers/graph.py
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Paper, PaperRelation

router = APIRouter(prefix='/api/v1/graph', tags=['Graph'])

@router.get('/relations')
def get_relations(
    discipline: str = Query(None),
    year_from: int = Query(None),
    year_to: int = Query(None),
    importance_min: int = Query(None),
    relation_types: str = Query(None),  # comma-separated
    db: Session = Depends(get_db),
):
    query = db.query(Paper)
    if discipline: query = query.filter(Paper.discipline == discipline)
    if year_from: query = query.filter(Paper.year >= year_from)
    if year_to: query = query.filter(Paper.year <= year_to)
    if importance_min: query = query.filter(Paper.importance >= importance_min)
    papers = query.all()
    paper_ids = [p.id for p in papers]
    rel_query = db.query(PaperRelation).filter(
        PaperRelation.source_paper_id.in_(paper_ids),
        PaperRelation.target_paper_id.in_(paper_ids),
    )
    if relation_types:
        types = relation_types.split(',')
        rel_query = rel_query.filter(PaperRelation.relation_type.in_(types))
    relations = rel_query.all()
    nodes = [{'id': p.id, 'title': p.title, 'discipline': p.discipline, 'importance': p.importance, 'year': p.year, 'keywords': p.keywords} for p in papers]
    links = [{'source': r.source_paper_id, 'target': r.target_paper_id, 'type': r.relation_type, 'strength': r.strength} for r in relations]
    return {'nodes': nodes, 'links': links}
```

- [ ] **Step 2: Update stats endpoints with filters**

Add query parameters `discipline`, `year_from`, `year_to`, `importance_min` to all three stats endpoints and update `stats_service.py` to apply these filters before aggregation.

- [ ] **Step 3: Register graph router in main.py**

```python
from .routers import graph
app.include_router(graph.router)
```

- [ ] **Step 4: Commit**

```bash
git add fast_api/
git commit -m "feat: add graph/relations endpoint and filtered stats"
```

---

### Task 5: Backend — arXiv Scraper Service

**Files:**
- Create: `fast_api/app/services/arxiv_scraper.py`
- Modify: `fast_api/app/main.py` (update lifespan scheduler)
- Modify: `fast_api/app/services/paper_generator.py` (replace logic)
- Modify: `fast_api/requirements.txt`

- [ ] **Step 1: Add dependencies**

```bash
echo "feedparser>=6.0.0" >> fast_api/requirements.txt
echo "httpx>=0.27.0" >> fast_api/requirements.txt
pip install feedparser httpx
```

- [ ] **Step 2: Create arXiv scraper**

```python
# fast_api/app/services/arxiv_scraper.py
import feedparser
import httpx
import re
from sqlalchemy.orm import Session

ARXIV_CATEGORIES = {
    'Computer Science': ['cs.AI', 'cs.CL', 'cs.CV', 'cs.LG', 'cs.NE'],
    'Physics': ['physics.quant-ph', 'physics.optics', 'astro-ph.CO'],
    'Mathematics': ['math.AG', 'math.NT', 'math.GT', 'math.ST'],
    'Biology': ['q-bio.GN', 'q-bio.NC', 'q-bio.BM'],
    'Chemistry': ['physics.chem-ph'],
    'Engineering': ['eess.SP', 'eess.SY', 'cs.RO'],
    'Humanities': ['cs.DL', 'stat.AP'],
}

STOP_WORDS = {'the','a','an','is','are','was','were','be','been','being','have','has','had','do','does','did','will','would','could','should','may','might','can','shall','you','your','we','our','they','their','its','it','this','that','these','those','of','in','to','for','on','with','at','by','from','as','into','through','during','before','after','above','below','between','and','or','not','but','if','while','about','into','up','down','out','no','new','more','also','such','than','only','other','some','any','each','all','both','few','most','other','using','based','which','when','where','how','what','who','whom','one','two','very','just','over','under','between'}

def extract_keywords(title: str, abstract: str) -> str:
    text = f"{title} {abstract}".lower()
    words = re.findall(r'\b[a-z]{4,}\b', text)
    freq = {}
    for w in words:
        if w not in STOP_WORDS:
            freq[w] = freq.get(w, 0) + 1
    sorted_words = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:8]
    return ', '.join(w for w, _ in sorted_words)

def map_discipline(arxiv_cat: str) -> str:
    for discipline, cats in ARXIV_CATEGORIES.items():
        if arxiv_cat in cats:
            return discipline
    return 'Computer Science'

def fetch_arxiv_papers(discipline: str = None, max_results: int = 5) -> list[dict]:
    import random
    if discipline:
        categories = ARXIV_CATEGORIES.get(discipline, ['cs.AI'])
    else:
        categories = [random.choice(sum(ARXIV_CATEGORIES.values(), []))]
    cat = random.choice(categories)
    url = f'http://export.arxiv.org/api/query?search_query=cat:{cat}&sortBy=submittedDate&sortOrder=descending&max_results={max_results}'
    feed = feedparser.parse(url)
    papers = []
    for entry in feed.entries:
        arxiv_id = entry.id.split('/abs/')[-1]
        papers.append({
            'arxiv_id': arxiv_id,
            'title': entry.title.strip().replace('\n', ' '),
            'authors': ', '.join(a.name for a in entry.authors)[:1000],
            'abstract': entry.summary.strip().replace('\n', ' ')[:2000],
            'year': int(entry.published[:4]) if entry.published else 2024,
            'link': entry.id,
            'discipline': map_discipline(cat),
        })
    return papers

def generate_paper_from_arxiv(db: Session):
    import random
    discipline = random.choice(list(ARXIV_CATEGORIES.keys()))
    papers = fetch_arxiv_papers(discipline, max_results=1)
    if not papers:
        return None
    data = papers[0]
    data['keywords'] = extract_keywords(data['title'], data['abstract'])
    data['importance'] = random.randint(2, 5)
    from ..models import Paper
    paper = Paper(**{k: v for k, v in data.items() if k != 'arxiv_id'})
    db.add(paper)
    db.commit()
    db.refresh(paper)
    build_relations(db, paper)
    return paper

def build_relations(db: Session, paper: Paper):
    existing = db.query(Paper).filter(Paper.id != paper.id).all()
    for other in existing:
        if paper.keywords and other.keywords:
            pk = set(paper.keywords.split(', '))
            ok = set((other.keywords or '').split(', '))
            shared = pk & ok
            if len(shared) >= 2:
                rel = PaperRelation(source_paper_id=paper.id, target_paper_id=other.id, relation_type='shared_keywords', strength=len(shared))
                db.add(rel)
        if paper.authors and other.authors:
            pa = set(paper.authors.split(', '))
            oa = set((other.authors or '').split(', '))
            if pa & oa:
                rel = PaperRelation(source_paper_id=paper.id, target_paper_id=other.id, relation_type='shared_authors', strength=len(pa & oa))
                db.add(rel)
    db.commit()
```

- [ ] **Step 3: Update main.py lifespan to use arXiv scraper**

Replace the `generate_and_broadcast` import/usage in `main.py` lifespan to import from `arxiv_scraper` instead of `paper_generator`. Change interval from 30s to 300s (5 minutes).

- [ ] **Step 4: Commit**

```bash
git add fast_api/
git commit -m "feat: replace random generator with arXiv API scraper + relation builder"
```

---

### Task 6: Frontend — Design System & Layout

**Files:**
- Modify: `vue_work/src/styles/global.css`
- Modify: `vue_work/src/App.vue`
- Create: `vue_work/src/components/layout/IconSidebar.vue`
- Delete: `vue_work/src/components/layout/AppHeader.vue`
- Delete: `vue_work/src/components/layout/AppSidebar.vue`
- Modify: `vue_work/src/components/layout/AppLayout.vue`

- [ ] **Step 1: Update global CSS with new design tokens**

```css
/* vue_work/src/styles/global.css */
*, *::before, *::after { margin: 0; padding: 0; box-sizing: border-box; }
:root {
  --bg: #faf8f5; --surface: #fff; --text: #2c2416; --text-secondary: #6b5f4a;
  --text-muted: #8c7a5a; --accent: #3d6b4f; --accent-light: #5b8c5a;
  --accent-pale: #8ab88a; --warn: #e6a23c; --border: #e8e4dc; --tag-bg: #f0ebe0;
  --sidebar-width: 56px; --filter-panel-width: 200px;
}
html, body, #app { height: 100%; font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif; background: var(--bg); color: var(--text); }
```

- [ ] **Step 2: Create IconSidebar component**

Build a 56px wide left sidebar with icon-only navigation items. On hover, expand to show text labels. Items: 星图(/), 论文(/papers), 学科(/knowledge), 统计(/stats), 我的(/mylib), and 登录(/login) button.

- [ ] **Step 3: Update AppLayout to use IconSidebar**

Replace the old header + sidebar structure with just `<IconSidebar />` on the left and `<router-view />` as the main content area. Remove el-container, use flexbox.

- [ ] **Step 4: Commit**

```bash
git add vue_work/src/
git commit -m "feat: implement new design system + icon sidebar layout"
```

---

### Task 7: Frontend — Auth Pages (Login/Register)

**Files:**
- Create: `vue_work/src/views/LoginPage.vue`
- Create: `vue_work/src/views/RegisterPage.vue`
- Create: `vue_work/src/stores/auth.js`
- Create: `vue_work/src/api/auth.js`
- Modify: `vue_work/src/router/index.js`
- Modify: `vue_work/src/api/request.js` (add auth interceptor)

- [ ] **Step 1: Create auth API module**

```javascript
// vue_work/src/api/auth.js
import request from './request'
export const login = (data) => request.post('/auth/login', data)
export const register = (data) => request.post('/auth/register', data)
```

- [ ] **Step 2: Create auth Pinia store**

Store handles: token (localStorage), user info, login/register actions, logout, isAuthenticated getter.

- [ ] **Step 3: Create LoginPage and RegisterPage**

Both use centered card layout (max-width 380px). Brand header "知识星图" with subtitle. Login: email + password + button + "去注册" link. Register: username + email + password + button + "去登录" link. ElementPlus form validation. On success, store token, redirect to `/`.

- [ ] **Step 4: Add routes and auth guard**

```javascript
// Add to router:
{ path: '/login', name: 'Login', component: () => import('@/views/LoginPage.vue') },
{ path: '/register', name: 'Register', component: () => import('@/views/RegisterPage.vue') },
```

Add `beforeEach` guard: routes with `meta.requiresAuth: true` redirect to `/login` if no token.

- [ ] **Step 5: Update axios interceptor to attach Bearer token**

```javascript
// In api/request.js, add request interceptor:
const token = localStorage.getItem('token')
if (token) config.headers.Authorization = `Bearer ${token}`
```

- [ ] **Step 6: Commit**

```bash
git add vue_work/src/
git commit -m "feat: add login/register pages with JWT auth flow"
```

---

### Task 8: Frontend — 3D Graph Homepage

**Files:**
- Create: `vue_work/src/views/HomePage.vue` (rewrite)
- Create: `vue_work/src/components/three/Graph3D.vue` (rewrite from StarMap3D)
- Create: `vue_work/src/components/three/FilterPanel.vue` (left filter panel)
- Create: `vue_work/src/components/three/DetailDrawer.vue` (right detail panel)
- Modify: `vue_work/src/stores/graph.js` (new store)
- Modify: `vue_work/src/api/graph.js` (new API)

- [ ] **Step 1: Create graph API**

```javascript
// vue_work/src/api/graph.js
import request from './request'
export const getRelations = (params) => request.get('/graph/relations', { params })
```

- [ ] **Step 2: Build FilterPanel (left side, 200px)**

Discipline multi-select checkboxes with color dots and counts. Year range with two input fields. Relation type checkboxes with line style previews. Importance minimum selector (stars). Apply button.

- [ ] **Step 3: Build Graph3D (Three.js force-directed 3D graph)**

Replace StarMap3D.vue. Use Three.js with:
- Node spheres: color by discipline, radius by importance (0.2-0.6)
- Connection lines: solid=引用, dashed=共引, dotted=同关键词
- OrbitControls with auto-rotate
- Raycaster for hover (glow effect + tooltip) and click
- Click → emit event to open DetailDrawer
- Drag nodes with DragControls or custom raycasting
- Particle flow on connections (small spheres moving along lines)
- Timeline slider at bottom: filter by year range
- Search bar at top: type-ahead, jump to matching node

- [ ] **Step 4: Build DetailDrawer (right panel, slides in on click)**

Shows: discipline tag, stars, title, authors, year, abstract excerpt, keywords, "Related papers" list with relation type labels, "View detail" button, bookmark toggle.

- [ ] **Step 5: Assemble HomePage**

```html
<div class="home-page">
  <FilterPanel @change="fetchData" />
  <div class="graph-area">
    <Graph3D :nodes="nodes" :links="links" @select="showDetail" />
  </div>
  <DetailDrawer v-if="selected" :paper="selected" @close="selected = null" />
</div>
```

- [ ] **Step 6: Commit**

```bash
git add vue_work/src/
git commit -m "feat: 3D force-directed graph homepage with filters and detail panel"
```

---

### Task 9: Frontend — Paper Square with Filters

**Files:**
- Modify: `vue_work/src/views/PaperSquare.vue` (rewrite)
- Modify: `vue_work/src/components/paper/SearchBar.vue`
- Modify: `vue_work/src/components/paper/FilterPanel.vue`
- Modify: `vue_work/src/components/paper/PaperCard.vue`
- Modify: `vue_work/src/stores/paper.js`

- [ ] **Step 1: Rewrite PaperCard with new design system**

CSS columns waterfall layout (3 columns). Card: white background, border `var(--border)`, 10px radius. Header: discipline colored tag + star rating. Title 14px bold. Author · year 11px muted. Abstract 12px with line clamp. Keywords as rounded pill tags in `var(--tag-bg)`.

- [ ] **Step 2: Rewrite SearchBar**

Full-width input with search icon prefix, 40px height, rounded 8px border.

- [ ] **Step 3: Rewrite FilterPanel**

Multi-row filter bar:
- Row 1: Search input
- Row 2: Discipline multi-select chips (selected = filled green, unselected = dashed outline, "+ 添加" to add), Year range, Importance minimum dropdown, Sort dropdown, "清除全部筛选" link
- Row 3: Summary line "当前筛选: CS + Physics · 2014-2026 · ≥★★★ → 85 篇"

- [ ] **Step 4: Rewrite PaperSquare view**

Layout: FilterPanel at top, waterfall cards below, pagination centered at bottom.

- [ ] **Step 5: Commit**

```bash
git add vue_work/src/
git commit -m "feat: redesign paper square with waterfall cards and enhanced filters"
```

---

### Task 10: Frontend — Paper Detail & Form

**Files:**
- Modify: `vue_work/src/views/PaperDetail.vue` (rewrite)
- Modify: `vue_work/src/views/PaperForm.vue` (rewrite)

- [ ] **Step 1: Rewrite PaperDetail**

Centered reading layout (max-width 720px). Top bar: back arrow + bookmark/edit/delete buttons. Meta row: discipline tag + stars + year. Title h1 26px. Authors. Keyword pills. Divider. Abstract 14px/1.85 line-height. Link. Notes section: textarea + add button + timeline of note cards (each with edit/delete).

- [ ] **Step 2: Rewrite PaperForm**

Centered form (max-width 640px). Two-column for authors+year, discipline+importance. Full-width for title, keywords, abstract, link. Pre-fill in edit mode. Submit button changes text based on mode. Cancel goes back.

- [ ] **Step 3: Commit**

```bash
git add vue_work/src/views/PaperDetail.vue vue_work/src/views/PaperForm.vue
git commit -m "feat: redesign paper detail (reading layout) and form (centered)"
```

---

### Task 11: Frontend — Knowledge Graph & Stats Pages

**Files:**
- Modify: `vue_work/src/views/KnowledgeBase.vue` (rewrite)
- Modify: `vue_work/src/components/knowledge/KnowledgeGraph.vue`
- Modify: `vue_work/src/views/StatsPage.vue` (rewrite)
- Modify: `vue_work/src/components/charts/PieChart.vue`
- Modify: `vue_work/src/components/charts/BarChart.vue`
- Modify: `vue_work/src/components/charts/TagCloud.vue`

- [ ] **Step 1: Rewrite KnowledgeBase**

Horizontal tab bar for 7 disciplines. ECharts force-directed graph in main area. Node click shows concept description in floating card. Use new color palette.

- [ ] **Step 2: Rewrite StatsPage**

Add filter bar at top: discipline dropdown, year range, importance minimum. Summary stat cards row (filtered count / disciplines / peak year / keywords count). Grid: pie (left) + bar (right), tag cloud (full width below). All charts respond to filter changes. Bottom text showing current data scope.

- [ ] **Step 3: Commit**

```bash
git add vue_work/src/
git commit -m "feat: redesign knowledge graph and stats pages with filters"
```

---

### Task 12: Frontend — Personal Library with Mastery

**Files:**
- Modify: `vue_work/src/views/PersonalLib.vue` (rewrite)
- Modify: `vue_work/src/stores/personal.js`

- [ ] **Step 1: Rewrite PersonalLib**

Three tabs: 我的提交 / 我的收藏 / 阅读笔记

My submissions tab: grid of cards (same as PaperSquare but smaller). Each card has edit/delete action links.

My bookmarks tab: list items. Each shows: discipline tag, title, authors, year, mastery dropdown on right, bookmark star. Mastery dropdown: 5 options with colored borders (unread=gray, reading=gold, understanding=green, mastered=dark green, applied=dark green + checkmark). Reading state shows progress bar. Top section: 4 stat cards (mastered+applied count, in-progress count, unread count, overall mastery %).

Reading notes tab: timeline with note content, associated paper tag, edit/delete actions.

- [ ] **Step 2: Commit**

```bash
git add vue_work/src/
git commit -m "feat: redesign personal library with 5-level mastery system"
```

---

### Task 13: Frontend — WebSocket Integration

**Files:**
- Modify: `vue_work/src/composables/useWebSocket.js` (update)
- Modify: `vue_work/src/stores/websocket.js` (update)
- Modify: `vue_work/src/App.vue` (init WebSocket on auth)

- [ ] **Step 1: Update WebSocket composable**

Connect on login, disconnect on logout. Pass token as query param. Handle new_paper messages: push to store, show ElNotification. Reconnect with exponential backoff.

- [ ] **Step 2: Update WebSocket store**

Track connected state, new paper queue, unread count. Add markAllRead action. Show notification badge in sidebar "我的" item.

- [ ] **Step 3: Commit**

```bash
git add vue_work/src/
git commit -m "feat: WebSocket real-time paper push with notifications"
```

---

### Task 14: Seed Data & Integration Testing

**Files:**
- Modify: `fast_api/app/seed.py`

- [ ] **Step 1: Update seed script**

Create a test user (test@example.com / password123). Add 25 papers with keywords. Add bookmarks with various mastery levels. Add notes. Add concept nodes and relations. Add paper relations (shared_keywords, shared_authors).

- [ ] **Step 2: Install all dependencies and verify**

```bash
cd fast_api && pip install -r requirements.txt && python -m app.seed
cd vue_work && npm install
```

- [ ] **Step 3: Start both servers and test all pages**

```bash
cd fast_api && uvicorn app.main:app --host 0.0.0.0 --port 8000 &
cd vue_work && npx vite --host 0.0.0.0 &
```

Verify: login → 3D graph loads → filter → click node → detail drawer → navigate to papers → search/filter → view detail → add notes → edit paper → delete paper → knowledge graph → stats with filters → personal library with mastery → WebSocket receives new papers.

- [ ] **Step 4: Commit**

```bash
git add .
git commit -m "feat: seed data update and integration verification"
```

---

### Task 15: Git — Merge to Main and Push

**Files:** none

- [ ] **Step 1: Push v1.0.0 branch**

```bash
git push -u origin v1.0.0
```

- [ ] **Step 2: Merge v1.0.0 into main**

```bash
git checkout main
git merge v1.0.0
git push origin main
```

