from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import students, classes, subjects, class_subjects

app = FastAPI(title="School Register API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(students.router)
app.include_router(classes.router)
app.include_router(subjects.router)
app.include_router(class_subjects.router)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/")
def root():
    return {"message": "School Register API", "docs": "/docs"}
