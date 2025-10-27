"""
Plugin Manager
Handles plugin loading, activation, and lifecycle management
"""

import os
import sys
import importlib
import importlib.util
from pathlib import Path
from typing import Dict, List, Optional, Type, Any, Callable
import logging
from datetime import datetime
import threading

from .base import BasePlugin, PluginMetadata, PluginStatus, PluginPriority
from .registry import PluginRegistry
from .loader import PluginLoader
from .hooks import HookManager

logger = logging.getLogger(__name__)


class PluginManager:
    """Main plugin manager for the application"""

    def __init__(self, plugins_dir: Path = None):
        self.plugins_dir = plugins_dir or Path("plugins")
        self.registry = PluginRegistry()
        self.loader = PluginLoader(self.plugins_dir)
        self.hook_manager = HookManager()
        self._plugins: Dict[str, BasePlugin] = {}
        self._lock = threading.RLock()
        self._initialized = False

        # Plugin lifecycle hooks
        self._lifecycle_hooks = {
            'before_load': [],
            'after_load': [],
            'before_activate': [],
            'after_activate': [],
            'before_deactivate': [],
            'after_deactivate': [],
            'before_unload': [],
            'after_unload': []
        }

    def initialize(self) -> bool:
        """Initialize the plugin manager"""
        try:
            with self._lock:
                if self._initialized:
                    return True

                # Create plugins directory if it doesn't exist
                self.plugins_dir.mkdir(parents=True, exist_ok=True)

                # Load all available plugins
                self._load_all_plugins()

                # Activate enabled plugins
                self._activate_enabled_plugins()

                self._initialized = True
                logger.info("Plugin manager initialized successfully")
                return True

        except Exception as e:
            logger.error(f"Failed to initialize plugin manager: {e}")
            return False

    def _load_all_plugins(self) -> None:
        """Load all available plugins"""
        try:
            # Discover plugins
            plugin_paths = self.loader.discover_plugins()

            for plugin_path in plugin_paths:
                try:
                    self._load_plugin(plugin_path)
                except Exception as e:
                    logger.error(f"Failed to load plugin {plugin_path}: {e}")

        except Exception as e:
            logger.error(f"Failed to discover plugins: {e}")

    def _load_plugin(self, plugin_path: Path) -> bool:
        """Load a single plugin"""
        try:
            # Execute lifecycle hook
            self._execute_lifecycle_hook('before_load', plugin_path)

            # Load plugin module
            plugin_module = self.loader.load_plugin(plugin_path)

            # Get plugin class
            plugin_class = self.loader.get_plugin_class(plugin_module)

            if not plugin_class:
                logger.warning(f"No plugin class found in {plugin_path}")
                return False

            # Create plugin instance
            plugin_instance = plugin_class()

            # Validate plugin
            if not self._validate_plugin(plugin_instance):
                logger.warning(f"Plugin validation failed: {plugin_instance.metadata.name}")
                return False

            # Initialize plugin
            if not plugin_instance.initialize():
                logger.warning(f"Plugin initialization failed: {plugin_instance.metadata.name}")
                return False

            # Register plugin
            self.registry.register_plugin(plugin_instance)
            self._plugins[plugin_instance.metadata.name] = plugin_instance

            # Execute lifecycle hook
            self._execute_lifecycle_hook('after_load', plugin_instance)

            logger.info(f"Plugin loaded: {plugin_instance.metadata.name}")
            return True

        except Exception as e:
            logger.error(f"Failed to load plugin {plugin_path}: {e}")
            return False

    def _validate_plugin(self, plugin: BasePlugin) -> bool:
        """Validate plugin before loading"""
        try:
            # Check metadata
            if not plugin.metadata.name:
                logger.error("Plugin name is required")
                return False

            if not plugin.metadata.version:
                logger.error("Plugin version is required")
                return False

            # Check dependencies
            available_plugins = list(self._plugins.keys())
            if not plugin.validate_dependencies(available_plugins):
                logger.error(f"Plugin dependencies not met: {plugin.metadata.name}")
                return False

            # Check for conflicts
            if plugin.metadata.name in self._plugins:
                logger.error(f"Plugin already loaded: {plugin.metadata.name}")
                return False

            return True

        except Exception as e:
            logger.error(f"Plugin validation error: {e}")
            return False

    def _activate_enabled_plugins(self) -> None:
        """Activate all enabled plugins"""
        for plugin in self._plugins.values():
            if plugin.status == PluginStatus.LOADED:
                self.activate_plugin(plugin.metadata.name)

    def activate_plugin(self, plugin_name: str) -> bool:
        """Activate a plugin"""
        try:
            with self._lock:
                if plugin_name not in self._plugins:
                    logger.error(f"Plugin not found: {plugin_name}")
                    return False

                plugin = self._plugins[plugin_name]

                if plugin.status == PluginStatus.ACTIVE:
                    logger.warning(f"Plugin already active: {plugin_name}")
                    return True

                # Execute lifecycle hook
                self._execute_lifecycle_hook('before_activate', plugin)

                # Activate plugin
                if not plugin.activate():
                    logger.error(f"Plugin activation failed: {plugin_name}")
                    return False

                plugin.set_status(PluginStatus.ACTIVE)

                # Register hooks
                self._register_plugin_hooks(plugin)

                # Execute lifecycle hook
                self._execute_lifecycle_hook('after_activate', plugin)

                logger.info(f"Plugin activated: {plugin_name}")
                return True

        except Exception as e:
            logger.error(f"Failed to activate plugin {plugin_name}: {e}")
            return False

    def deactivate_plugin(self, plugin_name: str) -> bool:
        """Deactivate a plugin"""
        try:
            with self._lock:
                if plugin_name not in self._plugins:
                    logger.error(f"Plugin not found: {plugin_name}")
                    return False

                plugin = self._plugins[plugin_name]

                if plugin.status != PluginStatus.ACTIVE:
                    logger.warning(f"Plugin not active: {plugin_name}")
                    return True

                # Execute lifecycle hook
                self._execute_lifecycle_hook('before_deactivate', plugin)

                # Unregister hooks
                self._unregister_plugin_hooks(plugin)

                # Deactivate plugin
                if not plugin.deactivate():
                    logger.error(f"Plugin deactivation failed: {plugin_name}")
                    return False

                plugin.set_status(PluginStatus.INACTIVE)

                # Execute lifecycle hook
                self._execute_lifecycle_hook('after_deactivate', plugin)

                logger.info(f"Plugin deactivated: {plugin_name}")
                return True

        except Exception as e:
            logger.error(f"Failed to deactivate plugin {plugin_name}: {e}")
            return False

    def unload_plugin(self, plugin_name: str) -> bool:
        """Unload a plugin completely"""
        try:
            with self._lock:
                if plugin_name not in self._plugins:
                    logger.error(f"Plugin not found: {plugin_name}")
                    return False

                plugin = self._plugins[plugin_name]

                # Deactivate first if active
                if plugin.status == PluginStatus.ACTIVE:
                    self.deactivate_plugin(plugin_name)

                # Execute lifecycle hook
                self._execute_lifecycle_hook('before_unload', plugin)

                # Cleanup plugin
                if not plugin.cleanup():
                    logger.warning(f"Plugin cleanup failed: {plugin_name}")

                # Remove from registry
                self.registry.unregister_plugin(plugin_name)
                del self._plugins[plugin_name]

                # Execute lifecycle hook
                self._execute_lifecycle_hook('after_unload', plugin)

                logger.info(f"Plugin unloaded: {plugin_name}")
                return True

        except Exception as e:
            logger.error(f"Failed to unload plugin {plugin_name}: {e}")
            return False

    def _register_plugin_hooks(self, plugin: BasePlugin) -> None:
        """Register plugin hooks"""
        try:
            hooks = plugin.get_hooks()
            for hook_name, callbacks in hooks.items():
                for callback in callbacks:
                    self.hook_manager.register_hook(hook_name, callback)
                    logger.debug(f"Registered hook: {hook_name} for {plugin.metadata.name}")
        except Exception as e:
            logger.error(f"Failed to register hooks for {plugin.metadata.name}: {e}")

    def _unregister_plugin_hooks(self, plugin: BasePlugin) -> None:
        """Unregister plugin hooks"""
        try:
            hooks = plugin.get_hooks()
            for hook_name, callbacks in hooks.items():
                for callback in callbacks:
                    self.hook_manager.unregister_hook(hook_name, callback)
                    logger.debug(f"Unregistered hook: {hook_name} for {plugin.metadata.name}")
        except Exception as e:
            logger.error(f"Failed to unregister hooks for {plugin.metadata.name}: {e}")

    def _execute_lifecycle_hook(self, hook_name: str, plugin: Any) -> None:
        """Execute lifecycle hook"""
        try:
            if hook_name in self._lifecycle_hooks:
                for callback in self._lifecycle_hooks[hook_name]:
                    callback(plugin)
        except Exception as e:
            logger.error(f"Lifecycle hook failed: {hook_name}: {e}")

    def register_lifecycle_hook(self, hook_name: str, callback: Callable) -> None:
        """Register a lifecycle hook"""
        if hook_name in self._lifecycle_hooks:
            self._lifecycle_hooks[hook_name].append(callback)
            logger.debug(f"Registered lifecycle hook: {hook_name}")

    def get_plugin(self, plugin_name: str) -> Optional[BasePlugin]:
        """Get a plugin by name"""
        return self._plugins.get(plugin_name)

    def get_plugins_by_category(self, category: str) -> List[BasePlugin]:
        """Get plugins by category"""
        return [
            plugin for plugin in self._plugins.values()
            if plugin.metadata.category == category
        ]

    def get_active_plugins(self) -> List[BasePlugin]:
        """Get all active plugins"""
        return [
            plugin for plugin in self._plugins.values()
            if plugin.status == PluginStatus.ACTIVE
        ]

    def get_plugin_info(self, plugin_name: str) -> Optional[Dict[str, Any]]:
        """Get plugin information"""
        plugin = self.get_plugin(plugin_name)
        if plugin:
            return plugin.get_info()
        return None

    def list_plugins(self) -> List[Dict[str, Any]]:
        """List all plugins with their information"""
        return [plugin.get_info() for plugin in self._plugins.values()]

    def reload_plugin(self, plugin_name: str) -> bool:
        """Reload a plugin"""
        try:
            # Unload plugin
            if not self.unload_plugin(plugin_name):
                return False

            # Reload plugin
            plugin_path = self.plugins_dir / f"{plugin_name}.py"
            if plugin_path.exists():
                return self._load_plugin(plugin_path)

            return False

        except Exception as e:
            logger.error(f"Failed to reload plugin {plugin_name}: {e}")
            return False

    def execute_hook(self, hook_name: str, *args, **kwargs) -> List[Any]:
        """Execute a hook and return results"""
        return self.hook_manager.execute_hook(hook_name, *args, **kwargs)

    def get_hook_results(self, hook_name: str, *args, **kwargs) -> List[Any]:
        """Get hook execution results"""
        return self.hook_manager.get_hook_results(hook_name, *args, **kwargs)

    def shutdown(self) -> bool:
        """Shutdown plugin manager"""
        try:
            with self._lock:
                # Deactivate all plugins
                for plugin_name in list(self._plugins.keys()):
                    self.deactivate_plugin(plugin_name)

                # Unload all plugins
                for plugin_name in list(self._plugins.keys()):
                    self.unload_plugin(plugin_name)

                self._initialized = False
                logger.info("Plugin manager shutdown complete")
                return True

        except Exception as e:
            logger.error(f"Plugin manager shutdown failed: {e}")
            return False


# Global plugin manager instance
_plugin_manager: Optional[PluginManager] = None


def get_plugin_manager() -> PluginManager:
    """Get global plugin manager instance"""
    global _plugin_manager
    if _plugin_manager is None:
        _plugin_manager = PluginManager()
    return _plugin_manager


def initialize_plugin_manager(plugins_dir: Path = None) -> PluginManager:
    """Initialize and return plugin manager"""
    global _plugin_manager
    _plugin_manager = PluginManager(plugins_dir)
    _plugin_manager.initialize()
    return _plugin_manager
