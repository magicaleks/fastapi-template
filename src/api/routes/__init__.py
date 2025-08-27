from fastapi import APIRouter, Depends, Path

from src.api.responses import response_docs
from src.repo import DatabaseManager, get_database


router = APIRouter()


@router.get("/health", response_model=response_docs(None))
async def health():
    pass


@router.get("/get-file/{filepath:path}")
async def get_file(filepath: str = Path(), db: DatabaseManager = Depends(get_database)):
    pass

