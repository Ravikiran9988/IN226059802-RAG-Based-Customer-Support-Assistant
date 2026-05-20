from __future__ import annotations

from .logger import get_logger
from .vector_store import build_vector_store

logger = get_logger(__name__)


def main() -> None:
    logger.info("Starting document ingestion")
    try:
        build_vector_store()
        logger.info("Ingestion completed successfully")
    except Exception as error:
        logger.exception("Ingestion failed: %s", error)
        raise


if __name__ == "__main__":
    main()
