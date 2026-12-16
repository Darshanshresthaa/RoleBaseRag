from fastapi import FastAPI
from backend.database import get_db_connection
from backend.auth.router import router as auth_router
from contextlib import asynccontextmanager
from backend.rag.rag_router import router as rag

from backend.rag.vectorstore import load_or_create_vector_db
@asynccontextmanager
async def lifespan(app:FastAPI):
    print("Initiating DB Connection")

    app.state.vector_store = load_or_create_vector_db()


    print("Chroma DB connection Sucessful")

    yield




# ------------------------------
#  connecte to vector db when Fast API run

# ----------------------------------------



app = FastAPI(
    title="School Management API",
    description="API for managing school operations, including students, teachers, and classes.",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {"message": "Welcome to the School Management API"}


@app.get("/database-name")
def get_database_name():

    conn = get_db_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT current_database();")
            result = cursor.fetchone()[0]

        return {
            "database_name": result,
            "status": "success Connection Established"
        }

    finally:
        conn.close()



routers = [auth_router,rag]


for router in routers:
    app.include_router(router)





