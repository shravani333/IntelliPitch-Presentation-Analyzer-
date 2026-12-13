"""
Enhanced logging configuration
"""
from loguru import logger
import sys
from pathlib import Path

def setup_logging(log_dir: str = "logs"):
    """Configure logging with rotation and formatting"""
    
    # Create logs directory
    Path(log_dir).mkdir(exist_ok=True)
    
    # Remove default handler
    logger.remove()
    
    # Console handler with colors
    logger.add(
        sys.stdout,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
        level="INFO",
        colorize=True
    )
    
    # File handler for all logs
    logger.add(
        f"{log_dir}/app.log",
        rotation="500 MB",
        retention="10 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="DEBUG"
    )
    
    # File handler for errors only
    logger.add(
        f"{log_dir}/errors.log",
        rotation="100 MB",
        retention="30 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        level="ERROR"
    )
    
    return logger

# Global logger instance
app_logger = setup_logging()