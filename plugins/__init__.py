"""
Plugin System for Quotation System
Features: Dynamic loading, hot-swapping, and extensible architecture
"""

from .manager import PluginManager, get_plugin_manager
from .base import BasePlugin, PluginMetadata
from .registry import PluginRegistry
from .loader import PluginLoader
from .hooks import PluginHooks, HookManager

__all__ = [
    "PluginManager",
    "get_plugin_manager",
    "BasePlugin",
    "PluginMetadata",
    "PluginRegistry",
    "PluginLoader",
    "PluginHooks",
    "HookManager"
]
