from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from api.definitions.handlers import register_exception_handlers
from api.v1.router import api_router
from fastapi import FastAPI
from settings.base import SETTINGS


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    from db.session import engine

    yield
    await engine.dispose()


APP = FastAPI(
    title="Reporter service",
    description="""
## Report Generation Service

This service generates reports from various data sources using a pipeline architecture.

### How it works

1. **Create batches** - `POST /batches` with source configuration and desired reports.
   Attach a file via multipart if `source_provider=file`. For `raw` provider, pass data directly in `source` field.
2. **Processing** - Each batch spawns a background source task that reads and caches the data.
   Then individual report tasks run in parallel across multiple workers.
3. **Check status** - `GET /batches` for list, `GET /batches/{id}` for details with report statuses.
4. **Download result** - `GET /reports/{id}/result` to download the generated report file.
5. **Cleanup** - `DELETE /batches` or `DELETE /reports` to remove records and associated files.

### Source providers
- `file` - Upload CSV/JSON file via multipart
- `raw` - Pass JSON data directly in the request body
- `api` - Provide a URL to fetch data from (not yet implemented)
- `db` - Read from internal database (not yet implemented)

### Report types
- `EXPENSIVE` - Employees with salary > 3500 (outputs Name, Job)
- `YOUNG` - Employees aged 30 or under (outputs Name, Age, Job)

### Export formats
- `json` - JSON file output
""",
    openapi_url=f"{SETTINGS.base_url}" "/openapi.json",
    debug=SETTINGS.is_debug,
    docs_url=f"{SETTINGS.base_url}/docs",
    lifespan=lifespan,
    version="v1",
)

register_exception_handlers(APP)

APP.include_router(api_router, prefix=f"{SETTINGS.base_url}")


@APP.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
