from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from auth.dependencies import create_access_token
from routers import ideas, ideas_v2, movies, restaurants
import time

app = FastAPI(
    title="NetApp Automation API",
    version="1.0.0",
    description="Infrastructure automation platform"
)

# --- MIDDLEWARE ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_request_timing(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start
    response.headers["X-Response-Time"] = f"{duration:.3f}s"
    return response

@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # in production you'd check against a real user database
    # for now hardcode a test user
    if form_data.username != "kevin" or form_data.password != "netapp123":
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_access_token(data={"sub": form_data.username})
    return {"access_token": token, "token_type": "bearer"}

# --- ROUTERS ---
app.include_router(ideas.router)
app.include_router(ideas_v2.router)
app.include_router(movies.router)
app.include_router(restaurants.router)

# --- HEALTH CHECK ---
@app.get("/health")
async def health():
    return {"status": "ok"}
