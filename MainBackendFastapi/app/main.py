from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from strawberry.fastapi import GraphQLRouter

import app.models  # Register SQLAlchemy models before creating database tables.
from app.core.database import Base, engine
from app.core.migrations import upgrade_schema
from app.graphql.context import get_context
from app.graphql.schema import schema
from app.middleware.auth import KeycloakAuthMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    upgrade_schema()
    yield


app = FastAPI(lifespan=lifespan)
graphql_app = GraphQLRouter(schema, context_getter=get_context)
app.add_middleware(KeycloakAuthMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(graphql_app, prefix="/graphql")


@app.get("/")
async def root():
    return {"message": "Hello World"}
