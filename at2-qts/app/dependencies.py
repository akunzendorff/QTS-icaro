from typing import Annotated

from fastapi import Depends

from app.repository import InMemorySightingRepository, get_sighting_repository

RepositoryDep = Annotated[InMemorySightingRepository, Depends(get_sighting_repository)]
