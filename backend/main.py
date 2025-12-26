from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from config import settings
from app.api import api_router
from app.core.database import Base, engine


def _ensure_sqlite_schema() -> None:
    """
    轻量自迁移（Windows 本机部署优先）：
    - 新增 test_cases.group 列（若不存在）

    说明：为了避免引入 Alembic 的迁移成本，这里用 SQLite ALTER TABLE 做一次性补齐。
    """
    try:
        inspector = inspect(engine)
        tables = set(inspector.get_table_names())
        if "test_cases" not in tables:
            return

        cols = {c["name"] for c in inspector.get_columns("test_cases")}
        if "group" not in cols:
            with engine.begin() as conn:
                conn.execute(text('ALTER TABLE test_cases ADD COLUMN "group" VARCHAR(255)'))
    except Exception:
        # 自迁移失败不阻断启动（保持可用性），但建议后续用 Alembic 正式管理迁移
        return


def create_app() -> FastAPI:
    app = FastAPI(title="Charles API Recorder", version="1.0.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix="/api")

    @app.get("/api/health")
    async def health():
        return {"status": "healthy"}

    return app


# 建表 + 轻量迁移
Base.metadata.create_all(bind=engine)
_ensure_sqlite_schema()

app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)