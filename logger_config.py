"""
Centralized Logging Configuration
Provides consistent logging across the application
"""
import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional


class LoggerConfig:
    """Logger configuration manager"""
    
    _loggers = {}  # Cache for loggers
    
    @staticmethod
    def setup_logger(
        name: str = "quotation_app",
        log_dir: str = "logs",
        log_level: int = logging.INFO,
        max_bytes: int = 10 * 1024 * 1024,  # 10MB
        backup_count: int = 5
    ) -> logging.Logger:
        """
        Setup application logger with file and console handlers
        
        Args:
            name: Logger name
            log_dir: Directory to store log files
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            max_bytes: Maximum size of log file before rotation
            backup_count: Number of backup files to keep
            
        Returns:
            Configured logger instance
        """
        # Return cached logger if exists
        if name in LoggerConfig._loggers:
            return LoggerConfig._loggers[name]
        
        # Create logs directory
        log_path = Path(log_dir)
        log_path.mkdir(parents=True, exist_ok=True)
        
        # Create logger
        logger = logging.getLogger(name)
        logger.setLevel(log_level)
        
        # Avoid duplicate handlers
        if logger.handlers:
            return logger
        
        # Create formatters
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        simple_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Main log file handler (all logs)
        log_file = log_path / f"{name}_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(detailed_formatter)
        logger.addHandler(file_handler)
        
        # Error log file handler (errors only)
        error_file = log_path / f"{name}_error.log"
        error_handler = RotatingFileHandler(
            error_file,
            maxBytes=5 * 1024 * 1024,  # 5MB
            backupCount=3,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(detailed_formatter)
        logger.addHandler(error_handler)
        
        # Console handler (optional, for development)
        if os.getenv('DEBUG', '').lower() in ('true', '1', 'yes'):
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            console_handler.setFormatter(simple_formatter)
            logger.addHandler(console_handler)
        
        # Cache logger
        LoggerConfig._loggers[name] = logger
        
        return logger
    
    @staticmethod
    def get_logger(name: str = "quotation_app") -> logging.Logger:
        """
        Get existing logger or create new one
        
        Args:
            name: Logger name
            
        Returns:
            Logger instance
        """
        if name in LoggerConfig._loggers:
            return LoggerConfig._loggers[name]
        return LoggerConfig.setup_logger(name)
    
    @staticmethod
    def cleanup_old_logs(log_dir: str = "logs", days_to_keep: int = 30) -> int:
        """
        Clean up log files older than specified days
        
        Args:
            log_dir: Directory containing log files
            days_to_keep: Number of days to keep logs
            
        Returns:
            Number of files deleted
        """
        log_path = Path(log_dir)
        if not log_path.exists():
            return 0
        
        deleted_count = 0
        cutoff_time = datetime.now().timestamp() - (days_to_keep * 24 * 60 * 60)
        
        try:
            for log_file in log_path.glob("*.log*"):
                if log_file.stat().st_mtime < cutoff_time:
                    log_file.unlink()
                    deleted_count += 1
        except Exception as e:
            logging.error(f"Error cleaning up logs: {e}")
        
        return deleted_count
    
    @staticmethod
    def set_log_level(logger_name: str, level: int) -> None:
        """
        Set log level for a logger
        
        Args:
            logger_name: Name of the logger
            level: New log level (logging.DEBUG, INFO, WARNING, ERROR, CRITICAL)
        """
        if logger_name in LoggerConfig._loggers:
            LoggerConfig._loggers[logger_name].setLevel(level)


# Create global logger instances
app_logger = LoggerConfig.setup_logger("quotation_app")
db_logger = LoggerConfig.setup_logger("database")
pdf_logger = LoggerConfig.setup_logger("pdf_generator")


# Helper function for quick logging
def log_error(message: str, logger: Optional[logging.Logger] = None) -> None:
    """Quick error logging"""
    if logger is None:
        logger = app_logger
    logger.error(message)


def log_info(message: str, logger: Optional[logging.Logger] = None) -> None:
    """Quick info logging"""
    if logger is None:
        logger = app_logger
    logger.info(message)


def log_warning(message: str, logger: Optional[logging.Logger] = None) -> None:
    """Quick warning logging"""
    if logger is None:
        logger = app_logger
    logger.warning(message)


def log_debug(message: str, logger: Optional[logging.Logger] = None) -> None:
    """Quick debug logging"""
    if logger is None:
        logger = app_logger
    logger.debug(message)


# Export
__all__ = [
    'LoggerConfig',
    'app_logger',
    'db_logger',
    'pdf_logger',
    'log_error',
    'log_info',
    'log_warning',
    'log_debug'
]
