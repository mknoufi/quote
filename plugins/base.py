"""
Base Plugin Classes
Defines the interface and metadata for all plugins
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class PluginStatus(str, Enum):
    """Plugin status enumeration"""
    LOADED = "loaded"
    ACTIVE = "active"
    INACTIVE = "inactive"
    ERROR = "error"
    DISABLED = "disabled"


class PluginPriority(int, Enum):
    """Plugin priority levels"""
    CRITICAL = 0
    HIGH = 1
    NORMAL = 2
    LOW = 3
    BACKGROUND = 4


@dataclass
class PluginMetadata:
    """Plugin metadata information"""
    name: str
    version: str
    description: str
    author: str
    email: Optional[str] = None
    website: Optional[str] = None
    license: str = "MIT"
    dependencies: List[str] = None
    min_system_version: str = "1.0.0"
    max_system_version: Optional[str] = None
    category: str = "general"
    tags: List[str] = None
    icon: Optional[str] = None
    screenshots: List[str] = None
    documentation_url: Optional[str] = None
    support_url: Optional[str] = None
    created_at: datetime = None
    updated_at: datetime = None

    def __post_init__(self):
        """Post-initialization setup"""
        if self.dependencies is None:
            self.dependencies = []
        if self.tags is None:
            self.tags = []
        if self.screenshots is None:
            self.screenshots = []
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()


class BasePlugin(ABC):
    """Base class for all plugins"""

    def __init__(self):
        self.metadata = self.get_metadata()
        self.status = PluginStatus.LOADED
        self.priority = PluginPriority.NORMAL
        self.config = {}
        self.logger = logging.getLogger(f"plugin.{self.metadata.name}")
        self._hooks = {}
        self._initialized = False

    @abstractmethod
    def get_metadata(self) -> PluginMetadata:
        """Get plugin metadata"""
        pass

    @abstractmethod
    def initialize(self, config: Dict[str, Any] = None) -> bool:
        """Initialize the plugin"""
        pass

    @abstractmethod
    def activate(self) -> bool:
        """Activate the plugin"""
        pass

    @abstractmethod
    def deactivate(self) -> bool:
        """Deactivate the plugin"""
        pass

    @abstractmethod
    def cleanup(self) -> bool:
        """Cleanup plugin resources"""
        pass

    def get_config(self, key: str, default: Any = None) -> Any:
        """Get plugin configuration value"""
        return self.config.get(key, default)

    def set_config(self, key: str, value: Any) -> None:
        """Set plugin configuration value"""
        self.config[key] = value
        self.logger.debug(f"Configuration updated: {key} = {value}")

    def register_hook(self, hook_name: str, callback: Callable) -> None:
        """Register a hook callback"""
        if hook_name not in self._hooks:
            self._hooks[hook_name] = []
        self._hooks[hook_name].append(callback)
        self.logger.debug(f"Registered hook: {hook_name}")

    def unregister_hook(self, hook_name: str, callback: Callable = None) -> None:
        """Unregister a hook callback"""
        if hook_name in self._hooks:
            if callback:
                self._hooks[hook_name].remove(callback)
            else:
                del self._hooks[hook_name]
            self.logger.debug(f"Unregistered hook: {hook_name}")

    def get_hooks(self) -> Dict[str, List[Callable]]:
        """Get all registered hooks"""
        return self._hooks.copy()

    def is_initialized(self) -> bool:
        """Check if plugin is initialized"""
        return self._initialized

    def is_active(self) -> bool:
        """Check if plugin is active"""
        return self.status == PluginStatus.ACTIVE

    def get_status(self) -> PluginStatus:
        """Get plugin status"""
        return self.status

    def set_status(self, status: PluginStatus) -> None:
        """Set plugin status"""
        self.status = status
        self.logger.info(f"Status changed to: {status}")

    def get_priority(self) -> PluginPriority:
        """Get plugin priority"""
        return self.priority

    def set_priority(self, priority: PluginPriority) -> None:
        """Set plugin priority"""
        self.priority = priority
        self.logger.debug(f"Priority set to: {priority}")

    def validate_dependencies(self, available_plugins: List[str]) -> bool:
        """Validate plugin dependencies"""
        if not self.metadata.dependencies:
            return True

        missing_deps = [
            dep for dep in self.metadata.dependencies
            if dep not in available_plugins
        ]

        if missing_deps:
            self.logger.error(f"Missing dependencies: {missing_deps}")
            return False

        return True

    def get_info(self) -> Dict[str, Any]:
        """Get plugin information"""
        return {
            'metadata': {
                'name': self.metadata.name,
                'version': self.metadata.version,
                'description': self.metadata.description,
                'author': self.metadata.author,
                'category': self.metadata.category,
                'tags': self.metadata.tags
            },
            'status': self.status.value,
            'priority': self.priority.value,
            'initialized': self._initialized,
            'active': self.is_active(),
            'hooks_count': len(self._hooks)
        }


class QuotationPlugin(BasePlugin):
    """Base class for quotation-related plugins"""

    def __init__(self):
        super().__init__()
        self.quotation_data = {}

    def set_quotation_data(self, data: Dict[str, Any]) -> None:
        """Set quotation data for processing"""
        self.quotation_data = data
        self.logger.debug("Quotation data updated")

    def get_quotation_data(self) -> Dict[str, Any]:
        """Get current quotation data"""
        return self.quotation_data.copy()

    def process_quotation(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process quotation data (to be overridden by subclasses)"""
        return data

    def validate_quotation(self, data: Dict[str, Any]) -> bool:
        """Validate quotation data (to be overridden by subclasses)"""
        return True


class PDFPlugin(BasePlugin):
    """Base class for PDF-related plugins"""

    def __init__(self):
        super().__init__()
        self.pdf_data = None

    def set_pdf_data(self, pdf_bytes: bytes) -> None:
        """Set PDF data for processing"""
        self.pdf_data = pdf_bytes
        self.logger.debug("PDF data updated")

    def get_pdf_data(self) -> bytes:
        """Get current PDF data"""
        return self.pdf_data

    def process_pdf(self, pdf_bytes: bytes) -> bytes:
        """Process PDF data (to be overridden by subclasses)"""
        return pdf_bytes

    def validate_pdf(self, pdf_bytes: bytes) -> bool:
        """Validate PDF data (to be overridden by subclasses)"""
        return len(pdf_bytes) > 0


class NotificationPlugin(BasePlugin):
    """Base class for notification plugins"""

    def __init__(self):
        super().__init__()
        self.notification_config = {}

    def set_notification_config(self, config: Dict[str, Any]) -> None:
        """Set notification configuration"""
        self.notification_config = config
        self.logger.debug("Notification config updated")

    def send_notification(self, message: str, recipients: List[str], **kwargs) -> bool:
        """Send notification (to be overridden by subclasses)"""
        self.logger.info(f"Notification sent: {message} to {recipients}")
        return True

    def validate_recipients(self, recipients: List[str]) -> bool:
        """Validate notification recipients"""
        return len(recipients) > 0 and all(isinstance(r, str) for r in recipients)


class AnalyticsPlugin(BasePlugin):
    """Base class for analytics plugins"""

    def __init__(self):
        super().__init__()
        self.analytics_data = {}

    def track_event(self, event_name: str, data: Dict[str, Any] = None) -> None:
        """Track analytics event (to be overridden by subclasses)"""
        self.logger.debug(f"Event tracked: {event_name}")

    def get_analytics_data(self, start_date: datetime = None, end_date: datetime = None) -> Dict[str, Any]:
        """Get analytics data (to be overridden by subclasses)"""
        return {}

    def export_analytics(self, format: str = "json") -> bytes:
        """Export analytics data (to be overridden by subclasses)"""
        return b""


class IntegrationPlugin(BasePlugin):
    """Base class for external integration plugins"""

    def __init__(self):
        super().__init__()
        self.integration_config = {}
        self.connected = False

    def set_integration_config(self, config: Dict[str, Any]) -> None:
        """Set integration configuration"""
        self.integration_config = config
        self.logger.debug("Integration config updated")

    def connect(self) -> bool:
        """Connect to external service (to be overridden by subclasses)"""
        self.connected = True
        self.logger.info("Connected to external service")
        return True

    def disconnect(self) -> bool:
        """Disconnect from external service (to be overridden by subclasses)"""
        self.connected = False
        self.logger.info("Disconnected from external service")
        return True

    def is_connected(self) -> bool:
        """Check if connected to external service"""
        return self.connected

    def test_connection(self) -> bool:
        """Test connection to external service (to be overridden by subclasses)"""
        return True
