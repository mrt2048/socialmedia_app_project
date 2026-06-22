# FastAPI Course Notes

Organized in the order you've studied (00:00 → 10:33:45). Code examples pull from your own project files where relevant — your comments are quoted inline since they show what you understood at the time, which is useful for spotting where things have since clicked vs. where they're still fuzzy.

Each Part ends with practice assignments at three difficulty levels: 🟢 Easy, 🟡 Medium, 🔴 Hard.

---

## Part 1 — Environment & Project Setup

### 1.1 Python Virtual Env Basics
A virtual environment is an isolated Python install + package set per project. Without one, every project shares your global `site-packages`, so two projects needing different versions of the same library (e.g. FastAPI 0.95 vs 0.110) collide. A venv solves this by giving each project its own `lib` folder and its own `pip`.

Core commands (same on all platforms once you're inside the right shell):
```bash
python -m venv venv          # create a venv folder named "venv"
pip freeze > requirements.txt  # snapshot installed packages
pip install -r requirements.txt  # recreate the env elsewhere
```

### 1.2 Virtual Env on Windows
```powershell
python -m venv venv
venv\Scripts\activate.bat     # cmd
venv\Scripts\Activate.ps1     # PowerShell
```
If PowerShell blocks the activation script, you need to allow local scripts:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```
Your prompt should now show `(venv)` before the path — that's your confirmation it's active.

### 1.3 Virtual Env on Mac
```bash
python3 -m venv venv
source venv/bin/activate
deactivate    # to exit
```
On Mac, `python` often still points to Python 2 by default, so `python3` / `pip3` explicitly matters here in a way it usually doesn't on Windows.

### 1.4 Install Dependencies with pip
```bash
pip install fastapi uvicorn[standard] sqlalchemy psycopg2 python-jose[cryptography] passlib[bcrypt] pydantic-settings alembic
```
- `uvicorn` is the ASGI server that actually runs your FastAPI app.
- `psycopg2` (or `psycopg2-binary`) is the Postgres driver SQLAlchemy talks to underneath.
- `python-jose` and `passlib` are what your `oauth.py` and `utils.py` depend on for JWTs and hashing respectively.

#### 🟢 Easy
Create a fresh venv for a throwaway project, activate it, install just `requests`, run `pip freeze`, and confirm only `requests` and its dependencies show up (not your whole global package list).

#### 🟡 Medium
Take your current project's installed packages, generate `requirements.txt`, delete the venv entirely, recreate it from scratch using only that file, and confirm the app still runs.

#### 🔴 Hard
Set up two venvs for the same project pointing at two different FastAPI versions, and document one breaking change between them (check the FastAPI changelog).

---

## Part 2 — FastAPI Fundamentals

### 2.1 Starting FastAPI
```python
from fastapi import FastAPI
app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}
```
Run it with:
```bash
uvicorn main:app --reload
```
`main:app` means "in `main.py`, find the variable named `app`." `--reload` restarts the server on file changes — dev only, never use it in production.

Your `main.py` does exactly this, plus a leftover `print("test")` and a commented-out in-memory `my_posts` list from before you moved to the database — both harmless, just noise once you no longer need them.

### 2.2 Path Operations
A "path operation" = an HTTP verb (`GET`, `POST`, `PUT`, `DELETE`...) + a path (`/posts`) + a function. FastAPI maps the decorator to the verb:
```python
@app.get("/posts")
@app.post("/posts")
@app.put("/posts/{id}")
@app.delete("/posts/{id}")
```
Path parameters (`{id}`) are extracted automatically and passed as function arguments, with type conversion if you annotate them: `def get_post(id: int)` will 422 automatically if someone passes `id="abc"`.

### 2.3 Intro to Postman
Postman is a GUI HTTP client for manually firing requests at your API while you build it (before you have a frontend). You set the verb, URL, headers, and body, hit Send, and inspect the response. It's the manual equivalent of `curl` with a much friendlier interface, and it lets you save requests into **Collections** so you don't retype them every time.

### 2.4 HTTP Requests
The four you'll use constantly:
| Verb | Purpose | Body? |
|---|---|---|
| GET | Read data | No |
| POST | Create data | Yes |
| PUT | Replace/update data | Yes |
| DELETE | Remove data | Usually no |

Status code families matter: `2xx` success, `4xx` client error (bad request, not found, unauthorized), `5xx` server error (your bug, not theirs).

### 2.5 Schema Validation with Pydantic
Pydantic models define the *shape* of the JSON body FastAPI expects, and validate it automatically before your function even runs:
```python
from pydantic import BaseModel

class Post(BaseModel):
    title: str
    content: str
    published: bool = True   # default value, so it's optional
```
If a request body is missing `title` or sends `published: "yes"` instead of a real bool, FastAPI returns a `422 Unprocessable Entity` with a detailed error — you never write that validation code yourself.

Your `schema.py` builds on this same `Post` base for `PostCreate`:
```python
class PostCreate(Post):
    pass
```
This is the "input shape == output shape, for now" pattern — cheap today, but as you saw later, output ends up needing a *different* shape (with `id`, `owner_id`, `owner`), which is why `PostResponse` exists separately.

### 2.6 CRUD Operations (in-memory array stage)
Before the database, the course used a plain Python list as fake storage — useful for learning path operations without DB complexity layered on top.

**Storing in Array**
```python
my_posts = [{"title": "title1", "content": "content1", "id": 1}]
```

**Creating**
```python
@app.post("/posts")
def create_post(post: Post):
    post_dict = post.model_dump()
    post_dict['id'] = randrange(0, 1000000)
    my_posts.append(post_dict)
    return {"data": post_dict}
```
Your `post.py` still has this exact pattern commented out above the real ORM version — good that you kept it, it's a nice diff to look back at to see how much boilerplate the ORM removes.

**Postman Collections & saving requests** — group your create/get/update/delete requests into one Postman Collection per resource (Posts, Users, Auth) so the whole API surface is one click away instead of retyped each session.

**Retrieve One**
```python
@app.get("/posts/{id}")
def get_post(id: int):
    post = find_post(id)
    return {"post_detail": post}
```

**Path order matters** — FastAPI matches routes top-to-bottom, first match wins. If `/posts/{id}` is declared *before* `/posts/latest`, a request to `/posts/latest` gets swallowed by `{id}` (and fails trying to cast `"latest"` to int). Always declare specific/static paths before parameterized ones.

**Changing response status codes**
```python
@app.post("/posts", status_code=status.HTTP_201_CREATED)
```
Your `post.py` and `user.py` both do this correctly for creation routes — `201` for created, `204` for deletes with no body, `404` for not found, `403` for forbidden.

**Deleting**
```python
@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int):
    index = find_index_post(id)
    if index is None:
        raise HTTPException(status_code=404, detail=f"post with id {id} doesn't exist")
    my_posts.pop(index)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
```

**Updating**
```python
@app.put("/posts/{id}")
def update_post(id: int, post: Post):
    ...
```

### 2.7 Automatic Documentation
FastAPI generates two interactive docs UIs for free from your path operations and Pydantic models:
- `/docs` — Swagger UI, lets you actually fire test requests from the browser
- `/redoc` — ReDoc, a cleaner read-only reference view

Nothing extra needed to enable these; they exist as long as `app = FastAPI()` is running.

### 2.8 Python Packages
A package is just a directory with `__init__.py` (or, in newer Python, even without it — implicit namespace packages). Your `routers/` folder being importable as `from routers import post, user, auth, votes` in `main.py` is this in action — each router file is a module inside the `routers` package.

#### 🟢 Easy
Add a `/posts/count` route that returns how many posts exist in the array — and make sure you declare it *before* `/posts/{id}` so path order doesn't break it.

#### 🟡 Medium
Add basic pagination to the in-memory `GET /posts` (a `limit` query param) without a database — just Python list slicing.

#### 🔴 Hard
Rebuild the entire in-memory CRUD set using only `APIRouter` (no `@app` decorators) and mount it in `main.py`, before you've even seen routers formally introduced later in the course — predicting where the course is headed.

---

## Part 3 — PostgreSQL & SQL

### 3.1 Database Intro
A database persists data beyond the Python process's lifetime — your in-memory list resets every time `uvicorn` restarts; Postgres doesn't. Postgres specifically is a relational database: data lives in typed tables with defined relationships (foreign keys) between them, and you query it with SQL.

### 3.2 Postgres Install (Win/Mac)
Both platforms install a Postgres *server* (the long-running process that owns your data files) plus client tools. Key things to remember post-install: the default superuser is `postgres`, the default port is `5432`, and you'll set a password during install that you need for `config.py`'s `database_password`.

### 3.3 Database Schema & Tables
A schema groups related tables (Postgres ships a default `public` schema, which is what you're using). A table is rows + typed columns with constraints:
```sql
CREATE TABLE posts (
    id SERIAL PRIMARY KEY,
    title VARCHAR NOT NULL,
    content VARCHAR NOT NULL,
    published BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```
`SERIAL` auto-increments — this is the manual-SQL equivalent of what `models.py`'s `Column(Integer, primary_key=True)` generates for you via SQLAlchemy/Alembic.

### 3.4 Managing Postgres with PgAdmin GUI
PgAdmin is a GUI for browsing/querying Postgres without memorizing every command — tables, columns, constraints, and a built-in query tool all visible in a tree view. Good for *inspecting* state quickly; you'll still write raw SQL or rely on the ORM for actual app logic.

### 3.5 SQL Queries

**Your first query**
```sql
SELECT * FROM posts;
```

**WHERE**
```sql
SELECT * FROM posts WHERE id = 3;
```

**Operators** — `=`, `!=` / `<>`, `>`, `<`, `>=`, `<=`, `AND`, `OR`, `NOT`.

**IN**
```sql
SELECT * FROM posts WHERE id IN (1, 3, 5);
```

**Pattern matching with LIKE**
```sql
SELECT * FROM posts WHERE title LIKE '%fastapi%';   -- contains
SELECT * FROM posts WHERE title LIKE 'fastapi%';    -- starts with
```
This is exactly what `post.py`'s ORM `.filter(models.Post.title.contains(search))` compiles down to under the hood.

**Ordering Results**
```sql
SELECT * FROM posts ORDER BY created_at DESC;
```

**LIMIT & OFFSET**
```sql
SELECT * FROM posts LIMIT 10 OFFSET 20;   -- page 3 of 10-per-page
```
Your `get_posts` route exposes `limit` and `skip` as query params and maps them straight onto SQLAlchemy's `.limit()` / `.offset()`, which is this same SQL underneath.

### 3.6 Modifying Data
```sql
INSERT INTO posts (title, content) VALUES ('hi', 'hello') RETURNING *;
UPDATE posts SET content = 'updated' WHERE id = 3 RETURNING *;
DELETE FROM posts WHERE id = 3;
```
`RETURNING *` gives you the affected row back in the same query — useful so you don't need a second `SELECT` after an insert/update, and it's what SQLAlchemy's `db.refresh(new_post)` effectively replicates for you in ORM-land.

#### 🟢 Easy
Write raw SQL to find all posts where `published = false`, ordered by `created_at` ascending.

#### 🟡 Medium
Write a single SQL query that returns posts created in the last 7 days, using `WHERE created_at > NOW() - INTERVAL '7 days'`.

#### 🔴 Hard
Write a query using `IN` combined with a subquery: find all users who have created at least one post (`SELECT * FROM users WHERE id IN (SELECT owner_id FROM posts)`), then compare it mentally to how a SQLAlchemy join would express the same thing.

---

## Part 4 — Connecting FastAPI to Postgres (raw psycopg2)

### 4.1 Setup App Database
Before SQLAlchemy entered the picture, the course connects with raw `psycopg2`. Your `database.py` still has this attempt commented out at the bottom:
```python
#try:
    #conn=psycopg2.connect(host='Localhost',database='fastapidb',user='postgres',password='...',cursor_factory=RealDictCursor)
    #cursor=conn.cursor()
    #print("database success")
#except Exception as error:
    #print("failed")
    #print(error)
```
`RealDictCursor` makes rows come back as dicts (`{"id": 1, "title": "hi"}`) instead of bare tuples — much nicer to work with in Python and to return directly as JSON.

### 4.2 Connecting to Database w/ Python
The pattern: connect once at startup, retry with a delay if Postgres isn't ready yet (common when DB and app start at the same time, e.g. in Docker), keep the connection/cursor around for the life of the app.

### 4.3 Database CRUD (raw SQL via psycopg2)
```python
cursor.execute("SELECT * FROM posts")
posts = cursor.fetchall()

cursor.execute("INSERT INTO posts (title, content) VALUES (%s, %s) RETURNING *", (post.title, post.content))
new_post = cursor.fetchone()
conn.commit()   # nothing is persisted until you commit
```
Note `%s` placeholders, not f-strings — f-string interpolation into SQL is how you get SQL injection vulnerabilities; `psycopg2` parameterizes safely instead.

#### 🟢 Easy
Using raw psycopg2 (no ORM), write a function that fetches a single post by id and returns `None` if not found.

#### 🟡 Medium
Write the raw-SQL equivalent of an "upsert" (`INSERT ... ON CONFLICT (id) DO UPDATE`) for a posts table.

#### 🔴 Hard
Benchmark 1,000 inserts via raw psycopg2 one-row-at-a-time vs. `execute_values` batch insert, and explain the time difference.

---

## Part 5 — SQLAlchemy ORM

### 5.1 ORM Intro
An ORM (Object-Relational Mapper) lets you describe tables as Python classes and query them with Python method calls instead of writing raw SQL strings. The big wins: type safety, less string-building, and (with Alembic) automatic schema migrations generated from model changes.

### 5.2 SQLAlchemy Setup
Your `database.py`:
```python
engine = create_engine(sqlalchemy_database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()   # "all models will inherit from this class"

def get_db():
    db = SessionLocal()   # "create session with db"
    try:
        yield db
    finally:
        db.close()
```
`get_db` as a generator + `Depends(get_db)` is the dependency-injection pattern: FastAPI calls it, gets one DB session per request, and guarantees `db.close()` runs even if the route raises an exception — that `finally` is doing real work, not decoration.

One thing worth fixing soon: `database.py` currently has `print(settings.database_password)` and `print(sqlalchemy_database_url)` left in — the second one prints your password in plaintext to your console/logs every time the app starts. Safe to delete both now that the connection works.

### 5.3 Adding created_at Column
```python
created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('now()'))
```
`server_default` runs on the *database* side (Postgres fills it in), as opposed to a Python-side `default=`, which only fires if SQLAlchemy itself constructs the insert — `server_default` is more robust since it applies even to rows inserted by raw SQL or other clients.

### 5.4 ORM CRUD
From your `post.py`:
```python
# Get all
posts = db.query(models.Post).filter(models.Post.title.contains(search)).limit(limit).offset(skip).all()

# Create
new_post = models.Post(title=post.title, content=post.content, published=post.published, owner_id=get_current_user.id)
db.add(new_post)
db.commit()
db.refresh(new_post)   # "refresh new post to get id"

# Get by id
post = db.query(models.Post).filter(models.Post.id == id).first()

# Delete
post_query = db.query(models.Post).filter(models.Post.id == id)
post_query.delete(synchronize_session=False)
db.commit()

# Update
post_query.update(updated_post.model_dump(), synchronize_session=False)
db.commit()
```
`synchronize_session=False` tells SQLAlchemy not to bother syncing its in-memory session state with the bulk delete/update — fine here since you're not holding onto stale objects afterward, but worth knowing it's a deliberate performance tradeoff, not a default you'd want blindly everywhere.

#### 🟢 Easy
Add a `get_posts_by_owner(db, owner_id)` helper function using the ORM, separate from the route function.

#### 🟡 Medium
Add a `published` boolean query parameter to `get_posts` so callers can filter `?published=true`.

#### 🔴 Hard
Rewrite `get_posts` to support cursor-based pagination (using `id > last_seen_id` instead of `OFFSET`) and explain why this scales better for large tables.

---

## Part 6 — Pydantic Models & Response Models

### 6.1 Pydantic vs ORM Models
These are two *separate* things that happen to look similar — easy to conflate early on:
- **ORM models** (`models.py`, inheriting `Base`) describe the **database table**.
- **Pydantic models** (`schema.py`, inheriting `BaseModel`) describe the **JSON shape** going in/out of your API.

A request never touches `models.Post` directly — FastAPI validates the incoming JSON against `schema.PostCreate` first, *then* your route code builds a `models.Post(...)` from the validated fields.

### 6.2 Pydantic Models Deep Dive
`from_attributes = True` (Pydantic v2 name; older code/tutorials say `orm_mode = True`) is what lets a Pydantic model read attributes off a SQLAlchemy object directly:
```python
class UserResponse(BaseModel):
    email: EmailStr
    class Config:
        from_attributes = True
```
Without this, Pydantic expects a dict, and `UserResponse(some_sqlalchemy_user_object)` would fail.

`EmailStr` (from `pydantic[email]`) gives you free email-format validation — a malformed address gets rejected at the schema layer, before any of your code runs.

### 6.3 Response Model
`response_model=` on a route controls the *output* shape independent of what your function returns — it filters out any extra fields and validates the shape:
```python
@router.post("/createpost", response_model=schema.PostResponse)
```
Your `schema.PostOut` is a nested-shape example worth understanding closely:
```python
class PostOut(BaseModel):
    Post: PostResponse
    votes: int
    class Config:
        from_attributes = True
```
This exists because your joined query (`Post` + vote count) returns a SQLAlchemy `Row` object that looks like `(Post_instance, vote_count)` — `PostOut` models that exact two-field shape so FastAPI can serialize it correctly.

#### 🟢 Easy
Create a `PostResponse` variant called `PostSummary` that only exposes `id` and `title` (for a hypothetical lightweight list view), and use it as a different route's `response_model`.

#### 🟡 Medium
Add a custom Pydantic validator to `UserCreate` that rejects passwords under 8 characters, raising a clear validation error.

#### 🔴 Hard
Build a Pydantic model with a computed field (`@computed_field` in Pydantic v2) that derives `excerpt` from the first 100 characters of `content`, without storing it in the database.

---

## Part 7 — Users & Authentication (Part 1: Accounts)

### 7.1 Creating Users Table
Your `models.py`:
```python
class User(Base):
    __tablename__ = "users"
    email = Column(String, nullable=False, unique=True)
    password = Column(String, nullable=False)
    id = Column(Integer, primary_key=True, nullable=False)
```
`unique=True` on email is what makes Postgres itself reject duplicate-email signups at the database level — your migration's `UniqueConstraint('email')` is this same rule expressed at the schema layer.

### 7.2 User Registration Path Operation
From your `user.py`:
```python
@router.post("/users", status_code=status.HTTP_201_CREATED)
def create_user(user: schema.UserCreate, db: Session = Depends(get_db)):
    hashed_password = utils.hash(user.password)
    user.password = hashed_password
    new_user = models.User(email=user.email, password=user.password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
```
One gap worth flagging: this route has no `response_model`. Right now that means the raw `User` ORM object — **including the hashed password** — gets serialized straight into the JSON response. Adding `response_model=schema.UserResponse` (which only exposes `email`) fixes this; it's a one-line change with a real security payoff.

### 7.3 Hashing Passwords
Never store plaintext passwords. Your `utils.py`:
```python
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash(password: str):
    return pwd_context.hash(password)

def verify(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)
```
bcrypt is intentionally slow (it's a "work factor" hash) — that's a feature, not a flaw, since it makes brute-forcing leaked hashes much more expensive.

### 7.4 Refactor Hashing Logic
Pulling `hash()`/`verify()` into `utils.py` instead of inlining bcrypt calls in every route is exactly the kind of separation you've kept consistent across this whole project — `oauth.py` for token logic, `utils.py` for hashing, routers for HTTP concerns only.

### 7.5 Get User by ID
```python
@router.get("/users/{id}", response_model=schema.UserResponse)
def get_user(id: int, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == id).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"user with id {id} doesn't exist")
    return user
```
This one *does* have `response_model=UserResponse`, so the password never leaks here — worth making `create_user` consistent with it.

#### 🟢 Easy
Add `response_model=schema.UserResponse` to `create_user` and confirm via `/docs` that the password no longer appears in the example response.

#### 🟡 Medium
Add a `PATCH /users/{id}` route that lets a user update only their own email (using the current-user dependency to check ownership, same pattern as your post update/delete).

#### 🔴 Hard
Add a "change password" route that requires the current password to be supplied and verified before allowing the change — don't just trust the JWT alone for something this sensitive.

---

## Part 8 — FastAPI Routers

### 8.1 FastAPI Routers
`APIRouter` lets you split routes across files instead of one giant `main.py`. Each router is assembled independently, then mounted:
```python
# main.py
from routers import post, user, auth, votes
app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)
app.include_router(votes.router)
```
Your `main.py` does exactly this and is appropriately thin as a result — its only remaining jobs are creating the `FastAPI()` instance and wiring up routers.

### 8.2 Router Prefix
```python
router = APIRouter(prefix="/vote", tags=['Vote'])

@router.post("/")   # full path becomes POST /vote/
```
This is where your two `votes.py` versions actually diverge in a way that matters: one defines `@router.post("/")` (full path `/vote/`), the other defines `@router.post("/vote")` *on top of* the `/vote` prefix, producing `/vote/vote`. Only one of these is the route your frontend/Postman would actually be hitting — worth deciding which is canonical and deleting the other.

### 8.3 Router Tags
`tags=["Posts"]`, `tags=['Vote']` etc. group routes in the `/docs` Swagger UI — purely organizational, no effect on routing behavior.

#### 🟢 Easy
Add a `comments` router (even with a single placeholder route) and mount it in `main.py`, following the same prefix/tags pattern as `votes.py`.

#### 🟡 Medium
Split `post.py` further into `routers/posts/create.py`, `read.py`, `update.py`, `delete.py`, all sharing one `APIRouter` instance imported from a shared module, and confirm it still works identically.

#### 🔴 Hard
Add API versioning: mount the same routers under both `/api/v1/posts` and `/posts` (legacy alias), without duplicating route logic.

---

## Part 9 — JWT & OAuth2 Authentication (Part 2: Sessions)

### 9.1 JWT Token Basics
A JWT (JSON Web Token) is three base64 segments — `header.payload.signature` — where the signature proves the payload hasn't been tampered with, *without* the server needing to store session state. The payload (your `data` dict) is **readable by anyone** who has the token (it's base64, not encrypted) — never put a password or secret inside it. Your token only carries `user_id`, which is correct.

### 9.2 Login Process
The flow: client sends email+password → server verifies against the hashed password in the DB → server issues a signed JWT → client stores it and sends it back as `Authorization: Bearer <token>` on every subsequent request.

### 9.3 Creating Token
Your `oauth.py`:
```python
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
```
`exp` is a JWT-standard claim — `python-jose` automatically checks it on decode and raises `JWTError` once expired, you don't write that expiry check yourself.

### 9.4 OAuth2PasswordRequestForm
Your `auth.py`:
```python
@router.post("/login", response_model=schema.Token)
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == user_credentials.username).first()
    if not user:
        raise HTTPException(status_code=403, detail="Invalid Credentials")
    if not utils.verify(user_credentials.password, user.password):
        raise HTTPException(status_code=403, detail="Invalid Credentials")
    access_token = oauth.create_access_token(data={"user_id": user.id})
    return {"access_token": access_token, "token_type": "bearer"}
```
`OAuth2PasswordRequestForm` expects form-encoded data with a field literally named `username` (even though you're using it for email) — this is why `user_credentials.username` holds the email, not a typo.

A subtle but real fix worth making: returning the *same* "Invalid Credentials" message for both "no such user" and "wrong password" is correct, and you already do this — good, since it avoids leaking which emails are registered. Keep it that way if you ever refactor this.

### 9.5 Verify User is Logged In / 9.6 Fixing Bugs / 9.9 Fetching User in Protected Routes
```python
def verify_access_token(token: str, credentials_exception):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id: str = payload.get("user_id")
        if id is None:
            raise credentials_exception
        token_data = schema.TokenData(id=id)
    except JWTError:
        raise credentials_exception
    return token_data

def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(status_code=401, detail="Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})
    return verify_access_token(token, credentials_exception)
```
One thing to be aware of for "fixing bugs" specifically: `get_current_user` returns `TokenData` (which only has `.id`), but `post.py` calls `get_current_user.id` *and* treats it like a full user object in places (e.g. `post.owner_id != get_current_user.id` works fine since that's just `.id`, but be careful never to expect `.email` or other fields off it — they don't exist on `TokenData`). If you ever need the full `User` row in a route, you'd query `db.query(models.User).filter(models.User.id == current_user.id).first()` separately.

### 9.7 Protecting Routes
Adding `current_user: int = Depends(oauth.get_current_user)` (or `get_current_user` as the param name, as in your code) as a parameter is the whole mechanism — if the token's missing/invalid, the dependency raises `401` *before* your route body ever runs. Every mutating route in `post.py` and `votes.py` does this correctly.

### 9.8 Test Expired Token
Set `ACCESS_TOKEN_EXPIRE_MINUTES=1` temporarily, log in, wait past expiry, retry a protected route, confirm you get `401` — the easiest way to verify the `exp` claim is actually being enforced rather than just present.

#### 🟢 Easy
Add a `/users/me` route that uses `get_current_user` to return the logged-in user's own profile, no `id` in the path needed.

#### 🟡 Medium
Add a refresh-token flow: a long-lived refresh token issued at login, exchanged for a new short-lived access token via a `/refresh` route.

#### 🔴 Hard
Implement token revocation (e.g. a blocklist table checked in `verify_access_token`) so a logged-out token stops working immediately instead of just expiring naturally.

---

## Part 10 — Relationships & Ownership

### 10.1 SQL Relationship Basics
A foreign key is a column in one table that references the primary key of another, enforcing that you can't insert a post with an `owner_id` that doesn't exist in `users`. `ondelete="CASCADE"` (used throughout your `models.py`) means deleting a user automatically deletes their posts and votes too — worth being deliberate about, since it's destructive by design.

### 10.2 Postgres Foreign Keys
```sql
ALTER TABLE posts ADD CONSTRAINT post_users_fk
  FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE;
```
This is exactly what your `90826cde7e45_add_foreign_key_to_posts_table.py` migration runs via `op.create_foreign_key`.

### 10.3 SQLAlchemy Foreign Keys
```python
owner_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
owner = relationship("User")
```
The `Column(ForeignKey(...))` is the DB-level constraint; `relationship("User")` is the *Python-level* convenience that lets you write `post.owner.email` and get a lazy-loaded `User` object, without writing the join yourself.

### 10.4 Update Schema to Include User
```python
class PostResponse(BaseModel):
    ...
    owner: UserResponse
    class Config:
        from_attributes = True
```
Nested Pydantic models work the same way as flat ones — `from_attributes=True` recursively pulls `post.owner.email` off the SQLAlchemy relationship and validates it against `UserResponse`.

### 10.5 Assigning owner_id when Creating
```python
new_post = models.Post(..., owner_id=get_current_user.id)
```
The owner is never taken from the request body — only from the verified JWT. This is correct and important: if you trusted a client-supplied `owner_id`, anyone could create posts "owned by" someone else.

### 10.6 Delete and Update Only Your Own
```python
if post_to_update.owner_id != get_current_user.id:
    raise HTTPException(status_code=403, detail="Not authorized to perform requested action")
```
Present in both `update_post` and `delete_post` — correct ownership-check pattern, consistently applied.

### 10.7 Only Retrieving Logged-In User's Posts
Worth flagging directly: this was covered in the course, but your current `get_posts` doesn't filter by owner — it returns *all* posts regardless of who's asking, which is actually the more common real-world choice for a public feed (think: a blog where everyone sees everyone's posts, vs. a private notes app where you'd only ever see your own). If the intent is a shared feed, your current behavior is correct as-is and there's nothing to fix. If the intent was "my posts only," you'd add `.filter(models.Post.owner_id == get_current_user.id)`.

### 10.8 SQLAlchemy Relationships
Worth knowing for later: relationships default to lazy loading (a separate query fires the first time you access `.owner`). For listing many posts, this causes the classic N+1 query problem — one query for posts, then one more *per post* for its owner. `joinedload()` or an explicit `.join()` (which is what your `get_posts` already does manually with `func.count`) avoids this.

### 10.9 Query Parameters
```python
def get_posts(db: Session = Depends(get_db), get_current_user=Depends(oauth.get_current_user),
              limit: int = 8, skip: int = 0, search: Optional[str] = ""):
```
Any path-operation parameter not found in the path itself is automatically treated as a query parameter (`?limit=5&skip=10&search=fastapi`) — no extra decorator needed, just the function signature.

#### 🟢 Easy
Add an `?owner_id=` optional query parameter to `get_posts` so callers can filter to one user's posts without it being mandatory.

#### 🟡 Medium
Fix the N+1 risk by adding `joinedload(models.Post.owner)` to the `get_posts` query and confirm (via SQL echo logging) that it drops from N+1 queries to 1.

#### 🔴 Hard
Add a `Comment` model with its own foreign key to both `Post` and `User`, wire up the relationships on all three models, and expose nested comments inside `PostResponse`.

---

## Part 11 — Cleanup & Configuration

### 11.1 Cleanup main.py
The goal: `main.py` should only ever create the app and mount routers — no business logic, no stray `print()`s, no commented-out dead routes left in indefinitely (fine to keep temporarily while learning, worth pruning before this is "done").

### 11.2 Env Variables
Your `config.py`:
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_hostname: str
    database_port: str
    database_password: str
    database_name: str
    database_username: str
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int
    class Config():
        env_file = ".env"

settings = Settings()
```
`pydantic-settings` reads `.env`, validates each field's type, and fails fast at startup (not mid-request) if something's missing or malformed — much better than `os.environ.get(...)` scattered everywhere with no validation.

One note for later: in recent `pydantic-settings` versions, the nested `class Config` is the deprecated style — the current pattern is `model_config = SettingsConfigDict(env_file=".env")`. Not urgent (your version clearly still supports `Config`), but worth knowing if you ever bump the dependency and see a deprecation warning.

#### 🟢 Easy
Add a `debug: bool = False` setting, and use it to conditionally enable/disable the `/docs` route in production (`docs_url=None if not settings.debug else "/docs"`).

#### 🟡 Medium
Split settings into `DatabaseSettings` and `AuthSettings` nested models inside one `Settings` class, instead of one flat class.

#### 🔴 Hard
Add environment-specific `.env.development` / `.env.production` files and a mechanism (env var like `ENV=production`) that picks which one loads at startup.

---

## Part 12 — Votes / Likes

### 12.1 Vote/Like Theory
A vote is a many-to-many relationship between users and posts, except instead of a separate "likes count" column on `posts` (which would need careful concurrent-update handling), it's modeled as its own join table — one row per (user, post) vote, which also naturally prevents a user voting twice (composite primary key).

### 12.2 Votes Table
Your migration `c3f125356b8c_.py`:
```python
op.create_table('votes',
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('post_id', sa.Integer(), nullable=False),
    sa.ForeignKeyConstraint(['post_id'], ['posts.id'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('user_id', 'post_id')
)
```
The **composite primary key** `(user_id, post_id)` is the actual mechanism preventing duplicate votes — Postgres itself rejects a second insert of the same pair, independent of any application-level check.

### 12.3 Votes SQLAlchemy Model
```python
class Vote(Base):
    __tablename__ = "votes"
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    post_id = Column(Integer, ForeignKey("posts.id", ondelete="CASCADE"), primary_key=True)
```

### 12.4 Votes Route
Worth resolving directly, since both files are in your uploads and they disagree:

**Version A** (`@router.post("/")`, full path `/vote/`):
```python
def vote(vote: schema.Vote, db: Session = Depends(database.get_db), current_user: int = Depends(oauth.get_current_user)):
    post = db.query(models.Post).filter(models.Post.post_id == vote.post_id).first()
```
This has a real bug: `models.Post.post_id` doesn't exist — your `Post` model's primary key column is named `id`, not `post_id`. This line would raise an `AttributeError` at runtime, not a clean 404. The fix is `models.Post.id == vote.post_id`.

**Version B** (`@router.post("/vote")` on top of the `/vote` prefix, so the real path is `/vote/vote`):
This version skips the post-existence check entirely and goes straight to checking for an existing vote — meaning you could "vote" on a `post_id` that doesn't exist at all, and it would silently succeed.

The version worth keeping is closer to A, with the `post_id` bug fixed and a corrected route path (`@router.post("/")`so the final path is just `/vote`, matching the `prefix="/vote"` you've set):
```python
router = APIRouter(prefix="/vote", tags=['Vote'])

@router.post("/", status_code=status.HTTP_201_CREATED)
def vote(vote: schema.Vote, db: Session = Depends(database.get_db), current_user=Depends(oauth.get_current_user)):
    post = db.query(models.Post).filter(models.Post.id == vote.post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id: {vote.post_id} does not exist")
    vote_query = db.query(models.Vote).filter(models.Vote.post_id == vote.post_id, models.Vote.user_id == current_user.id)
    found_vote = vote_query.first()
    if vote.dir == 1:
        if found_vote:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"user {current_user.id} has already voted on post {vote.post_id}")
        new_vote = models.Vote(post_id=vote.post_id, user_id=current_user.id)
        db.add(new_vote)
        db.commit()
        return {"msg": "successfully added vote"}
    else:
        if not found_vote:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="vote does not exist")
        vote_query.delete(synchronize_session=False)
        db.commit()
        return {"msg": "successfully deleted vote"}
```
Delete the other file once you've confirmed this — having two `votes.py` is the kind of thing that silently bites you later if the wrong one gets imported.

#### 🟢 Easy
Apply the `post_id` fix above, then test in Postman: vote on a real post (should 201), vote again (should 409), vote on a fake post id like `999999` (should 404).

#### 🟡 Medium
Add a `GET /posts/{id}/votes/count` route returning just the vote count for one post, separate from the joined `get_posts`/`get_post` routes.

#### 🔴 Hard
Extend `Vote` to support downvotes as a third state (currently it's binary: voted or not) — add an actual `value` column (`+1`/`-1`) instead of using delete-to-unvote, and update the join query in `post.py` to sum values instead of counting rows.

---

## Part 13 — SQL Joins

### 13.1 SQL Joins
A `JOIN` combines rows from two tables based on a matching column. `LEFT JOIN` (what you're using) keeps every row from the left table even if there's no match on the right — essential here, since a post with zero votes still needs to appear in the results with `votes: 0`, not get dropped entirely (which an `INNER JOIN` would do).
```sql
SELECT posts.*, COUNT(votes.post_id) AS votes
FROM posts
LEFT JOIN votes ON posts.id = votes.post_id
GROUP BY posts.id;
```

### 13.2 Joins in SQLAlchemy
Your `post.py`:
```python
db.query(models.Post, func.count(models.Vote.post_id).label("votes")) \
  .join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True) \
  .group_by(models.Post.id) \
  .all()
```
`isouter=True` is SQLAlchemy's flag for `LEFT JOIN` — without it, you'd get an `INNER JOIN` and posts with zero votes would silently vanish from the response, which would be a frustrating bug to chase since it'd look like "some posts are missing" rather than an obvious join issue.

### 13.3 Get One with Joins
```python
post = db.query(models.Post, func.count(models.Vote.post_id).label("votes")) \
    .join(models.Vote, models.Vote.post_id == models.Post.id, isouter=True) \
    .group_by(models.Post.id) \
    .filter(models.Post.id == id) \
    .first()
```
Same join pattern as `get_posts`, just narrowed with an extra `.filter()` and `.first()` instead of `.all()`.

#### 🟢 Easy
Write the equivalent raw SQL for `get_post`'s joined query by hand (no ORM), and run it directly in PgAdmin to confirm it returns the same shape.

#### 🟡 Medium
Add a second join — bring in the post owner's email alongside the vote count in one query (3-table join: posts, votes, users).

#### 🔴 Hard
Replace the `func.count` join with a correlated subquery (`(SELECT COUNT(*) FROM votes WHERE votes.post_id = posts.id) AS votes`) instead, and compare the generated `EXPLAIN ANALYZE` query plans between the two approaches.

---

## Part 14 — Alembic Migrations

### 14.1 What is a Database Migration Tool
Without migrations, schema changes mean manually running `ALTER TABLE` on every environment (your laptop, staging, production) and hoping you remember every change in the right order. A migration tool tracks schema changes as version-controlled, ordered files — each one knows what it changes and how to undo it (`upgrade()` / `downgrade()`), and a metadata table in the DB itself (`alembic_version`) tracks which migrations have already run.

### 14.2 Alembic Setup
Your `env.py` wires Alembic to your actual app config instead of hardcoding a DB URL:
```python
config.set_main_option("sqlalchemy.url",
    f'postgresql+psycopg://{settings.database_username}:{settings.database_password}@{settings.database_hostname}:{settings.database_port}/{settings.database_name}')
target_metadata = Base.metadata
```
This means `alembic revision --autogenerate` can compare your live `models.py` definitions against the actual database schema and generate the diff automatically, rather than you writing every `op.add_column` by hand.

**Your actual migration chain, in order** (each `down_revision` points to the previous one — this is literally a linked list):
1. `ffbd63506682` — create `posts` table (note: original column was `Title` capitalized, this gets fixed later)
2. `7274b2edf373` — add `content` column to `posts`
3. `2ac9ab13f1d2` — add `users` table
4. `90826cde7e45` — add `owner_id` + foreign key from `posts` to `users`
5. `118c8be17e96` — add `published` and `created_at` to `posts`
6. `c3f125356b8c` — create `votes` table, fix `Title`→`title` casing, drop `created_at` from both `posts` and `users` (matches your current `models.py`, which has no `created_at` field at all)

Two commands you'll use constantly:
```bash
alembic revision --autogenerate -m "add col to post table"   # generate a new migration from model diffs
alembic upgrade head                                          # apply all pending migrations
alembic downgrade -1                                           # undo the most recent one
```

One real bug worth fixing in your own migration files, since you'll hit it the moment you actually run a downgrade: `118c8be17e96`'s `downgrade()` has
```python
op.drop_column('post', 'created_at')   # should be 'posts' (plural) — this will error
```
Small typo, but `alembic downgrade` would fail loudly on it the first time anyone tries to roll back past this revision.

#### 🟢 Easy
Fix the `'post'` → `'posts'` typo in `118c8be17e96`'s `downgrade()`, then test it: `alembic downgrade -1` followed by `alembic upgrade head` to confirm both directions now work cleanly.

#### 🟡 Medium
Add a new column (e.g. `posts.view_count`, integer, default 0) purely by editing `models.py`, then run `alembic revision --autogenerate` and inspect the generated file before applying it — confirm it produces exactly the diff you expect, nothing extra.

#### 🔴 Hard
Simulate a production-style rollback scenario: apply all 6 migrations to a fresh database, insert some test rows, then `alembic downgrade` two steps back, and explain (in your own notes) which data would be lost at each step and why — this is the kind of reasoning interviewers ask about directly.

---

## Appendix — Cleanup Checklist for Your Project

Quick-reference list of everything flagged above, in priority order:

1. **`database.py`** — remove `print(settings.database_password)` and `print(sqlalchemy_database_url)` (password leak in logs).
2. **`votes.py`** — you have two conflicting copies; keep one (fixed version with `models.Post.id`, not `post_id`), delete the other.
3. **`user.py`** — add `response_model=schema.UserResponse` to `create_user` so the hashed password stops appearing in the API response.
4. **`118c8be17e96` migration** — fix `op.drop_column('post', 'created_at')` → `'posts'`.
5. **`post.py`'s `delete_post`** — currently calls both `post_query.delete(synchronize_session=False)` and `db.delete(post)` back to back; these are redundant (the first already deletes the row) and worth simplifying to just one.
6. **`main.py`** — drop the leftover `print("test")` and the commented-out in-memory `my_posts` block once you're confident you won't need to reference it.

None of these are urgent blockers — the app works — but they're the kind of thing worth cleaning up before you'd call this portfolio-ready.
