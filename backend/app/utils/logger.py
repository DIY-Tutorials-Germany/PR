"""Re-export structlog logger for convenience."""

import structlog

logger = structlog.stdlib.get_logger()
