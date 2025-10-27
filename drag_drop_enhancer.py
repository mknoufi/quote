"""
Enhanced Drag and Drop Functionality for Canvas
- Improved object creation and manipulation
- Visual feedback and selection states
- Snap-to-grid functionality
- Element locking and grouping
- Undo/Redo support
"""

import streamlit as st
import json
from typing import Dict, List, Tuple, Optional


class DragDropEnhancer:
    """Enhanced drag and drop canvas controller"""
    
    def __init__(self, key_prefix: str = ""):
        self.key_prefix = key_prefix
        self.grid_size = 5  # Snap to 5px grid
        self.max_history = 20  # Keep 20 undo steps
        
    def init_drag_state(self):
        """Initialize drag and drop state tracking"""
        if f"{self.key_prefix}drag_history" not in st.session_state:
            st.session_state[f"{self.key_prefix}drag_history"] = []
        
        if f"{self.key_prefix}drag_future" not in st.session_state:
            st.session_state[f"{self.key_prefix}drag_future"] = []
        
        if f"{self.key_prefix}selected_element" not in st.session_state:
            st.session_state[f"{self.key_prefix}selected_element"] = None
        
        if f"{self.key_prefix}locked_elements" not in st.session_state:
            st.session_state[f"{self.key_prefix}locked_elements"] = set()
        
        if f"{self.key_prefix}element_groups" not in st.session_state:
            st.session_state[f"{self.key_prefix}element_groups"] = {}
    
    def create_enhanced_object(self, elem_name: str, elem_label: str, 
                               position: Tuple[int, int], size: Tuple[int, int],
                               color: str = "#0000FF", is_draggable: bool = True) -> Dict:
        """
        Create an enhanced Fabric.js object with full properties
        
        Args:
            elem_name: Element identifier
            elem_label: Display label
            position: (x, y) coordinates
            size: (width, height) dimensions
            color: Hex color code
            is_draggable: Whether object can be dragged
        
        Returns:
            Enhanced object dict with all properties
        """
        x, y = position
        w, h = size
        
        return {
            # Core properties
            "id": elem_name,
            "type": "rect",
            "left": int(x),
            "top": int(y),
            "width": int(w),
            "height": int(h),
            
            # Appearance
            "fill": color,
            "stroke": color,
            "strokeWidth": 2,
            "opacity": 1,
            
            # Interaction
            "selectable": is_draggable,  # ✅ Allow selection & dragging
            "evented": is_draggable,     # ✅ Allow events
            "hasControls": is_draggable, # ✅ Show resize handles
            "hasBorders": is_draggable,  # ✅ Show selection border
            
            # Constraints
            "lockRotation": True,        # Prevent rotation
            "lockSkewingX": True,        # Prevent skew
            "lockSkewingY": True,
            "lockScalingX": False,       # Allow resize
            "lockScalingY": False,
            
            # Performance
            "perPixelTargetFind": False,
            "transparentCorners": True,
            "noScaleCache": False,
            
            # Custom properties
            "element_name": elem_name,
            "element_label": elem_label,
            "isDraggable": is_draggable,
        }
    
    def create_label_object(self, elem_name: str, elem_label: str,
                            position: Tuple[int, int], font_size: int = 12,
                            color: str = "#000000") -> Dict:
        """Create a text label object"""
        x, y = position
        
        return {
            "type": "text",
            "left": int(x) + 4,
            "top": int(y) + 4,
            "text": elem_label,
            "fontSize": font_size,
            "fill": color,
            "opacity": 0.8,
            "selectable": False,
            "evented": False,
            "element_name": elem_name,
            "isLabel": True,
        }
    
    def snap_to_grid(self, value: int, grid_size: Optional[int] = None) -> int:
        """Snap value to grid"""
        if grid_size is None:
            grid_size = self.grid_size
        
        return (value // grid_size) * grid_size
    
    def snap_position(self, position: Tuple[int, int], 
                      grid_size: Optional[int] = None) -> Tuple[int, int]:
        """Snap position (x, y) to grid"""
        if grid_size is None:
            grid_size = self.grid_size
        
        x, y = position
        return (self.snap_to_grid(x, grid_size), self.snap_to_grid(y, grid_size))
    
    def save_to_history(self, state: Dict):
        """Save current state to undo history"""
        history = st.session_state.get(f"{self.key_prefix}drag_history", [])
        
        # Limit history size
        if len(history) >= self.max_history:
            history.pop(0)
        
        history.append(json.dumps(state, default=str))
        st.session_state[f"{self.key_prefix}drag_history"] = history
        
        # Clear redo history when new action is taken
        st.session_state[f"{self.key_prefix}drag_future"] = []
    
    def undo(self) -> Optional[Dict]:
        """Undo last change"""
        history = st.session_state.get(f"{self.key_prefix}drag_history", [])
        
        if not history:
            st.warning("⚠️ Nothing to undo")
            return None
        
        # Pop from history
        state_json = history.pop()
        
        # Save to redo
        future = st.session_state.get(f"{self.key_prefix}drag_future", [])
        future.append(state_json)
        st.session_state[f"{self.key_prefix}drag_future"] = future
        
        # Restore previous state
        return json.loads(history[-1]) if history else None
    
    def redo(self) -> Optional[Dict]:
        """Redo last undone change"""
        future = st.session_state.get(f"{self.key_prefix}drag_future", [])
        
        if not future:
            st.warning("⚠️ Nothing to redo")
            return None
        
        state_json = future.pop()
        
        # Add back to history
        history = st.session_state.get(f"{self.key_prefix}drag_history", [])
        history.append(state_json)
        st.session_state[f"{self.key_prefix}drag_history"] = history
        
        return json.loads(state_json)
    
    def lock_element(self, elem_name: str):
        """Lock element to prevent dragging"""
        locked = st.session_state.get(f"{self.key_prefix}locked_elements", set())
        locked.add(elem_name)
        st.session_state[f"{self.key_prefix}locked_elements"] = locked
    
    def unlock_element(self, elem_name: str):
        """Unlock element to allow dragging"""
        locked = st.session_state.get(f"{self.key_prefix}locked_elements", set())
        locked.discard(elem_name)
        st.session_state[f"{self.key_prefix}locked_elements"] = locked
    
    def is_locked(self, elem_name: str) -> bool:
        """Check if element is locked"""
        locked = st.session_state.get(f"{self.key_prefix}locked_elements", set())
        return elem_name in locked
    
    def group_elements(self, group_name: str, elements: List[str]):
        """Group multiple elements for batch operations"""
        groups = st.session_state.get(f"{self.key_prefix}element_groups", {})
        groups[group_name] = set(elements)
        st.session_state[f"{self.key_prefix}element_groups"] = groups
    
    def get_group(self, group_name: str) -> List[str]:
        """Get elements in a group"""
        groups = st.session_state.get(f"{self.key_prefix}element_groups", {})
        return list(groups.get(group_name, []))
    
    def calculate_alignment_guides(self, obj_x: int, obj_y: int, 
                                   all_objects: List[Dict],
                                   snap_distance: int = 10) -> Tuple[bool, bool, int, int]:
        """
        Calculate alignment guides to help with positioning
        
        Returns:
            (snap_x, snap_y, snap_x_val, snap_y_val)
        """
        snap_x = False
        snap_y = False
        snap_x_val = obj_x
        snap_y_val = obj_y
        
        for other_obj in all_objects:
            if other_obj.get("id") == obj_x:  # Skip self
                continue
            
            other_x = other_obj.get("left", 0)
            other_y = other_obj.get("top", 0)
            
            # Check horizontal alignment
            if abs(obj_x - other_x) < snap_distance:
                snap_x = True
                snap_x_val = other_x
            
            # Check vertical alignment
            if abs(obj_y - other_y) < snap_distance:
                snap_y = True
                snap_y_val = other_y
        
        return snap_x, snap_y, snap_x_val, snap_y_val
    
    def show_drag_controls(self):
        """Display drag and drop control panel"""
        st.markdown("### 🎮 Drag & Drop Controls")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if st.button("↩️ Undo", key=f"{self.key_prefix}undo_btn"):
                undo_state = self.undo()
                if undo_state:
                    st.success("✅ Undo completed")
                    st.rerun()
        
        with col2:
            if st.button("↪️ Redo", key=f"{self.key_prefix}redo_btn"):
                redo_state = self.redo()
                if redo_state:
                    st.success("✅ Redo completed")
                    st.rerun()
        
        with col3:
            snap_enabled = st.checkbox(
                "📏 Snap to Grid",
                value=True,
                key=f"{self.key_prefix}snap_enabled",
                help="Align objects to 5px grid"
            )
        
        with col4:
            show_guides = st.checkbox(
                "📐 Show Alignment Guides",
                value=True,
                key=f"{self.key_prefix}show_guides",
                help="Show visual guides when aligning objects"
            )
        
        return snap_enabled, show_guides
    
    def show_element_controls(self, element_states: Dict):
        """Show individual element lock/unlock controls"""
        st.markdown("### 🔒 Element Controls")
        
        locked = st.session_state.get(f"{self.key_prefix}locked_elements", set())
        
        # Create two columns: locked and unlocked
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🔓 Unlocked (Draggable)**")
            for elem_name, props in element_states.items():
                if not props.get("visible", True):
                    continue
                
                if elem_name not in locked:
                    if st.button(f"🔒 Lock {props.get('label', elem_name)}", 
                                key=f"{self.key_prefix}lock_{elem_name}"):
                        self.lock_element(elem_name)
                        st.success(f"✅ Locked {props.get('label', elem_name)}")
                        st.rerun()
        
        with col2:
            st.markdown("**🔐 Locked (Protected)**")
            for elem_name, props in element_states.items():
                if not props.get("visible", True):
                    continue
                
                if elem_name in locked:
                    if st.button(f"🔓 Unlock {props.get('label', elem_name)}", 
                                key=f"{self.key_prefix}unlock_{elem_name}"):
                        self.unlock_element(elem_name)
                        st.success(f"✅ Unlocked {props.get('label', elem_name)}")
                        st.rerun()
    
    def apply_position_constraints(self, position: Tuple[int, int], 
                                   canvas_width: int, canvas_height: int,
                                   obj_width: int, obj_height: int) -> Tuple[int, int]:
        """Keep objects within canvas bounds"""
        x, y = position
        
        # Minimum bounds
        x = max(0, x)
        y = max(0, y)
        
        # Maximum bounds
        x = min(x, canvas_width - obj_width)
        y = min(y, canvas_height - obj_height)
        
        return (x, y)
    
    def get_performance_metrics(self) -> Dict:
        """Get drag and drop performance metrics"""
        history_len = len(st.session_state.get(f"{self.key_prefix}drag_history", []))
        future_len = len(st.session_state.get(f"{self.key_prefix}drag_future", []))
        locked_count = len(st.session_state.get(f"{self.key_prefix}locked_elements", set()))
        group_count = len(st.session_state.get(f"{self.key_prefix}element_groups", {}))
        
        return {
            "undo_steps": history_len,
            "redo_steps": future_len,
            "locked_elements": locked_count,
            "element_groups": group_count,
        }


def show_drag_drop_info():
    """Display drag and drop tips and tricks"""
    with st.expander("💡 **Drag & Drop Tips & Tricks**"):
        st.markdown("""
        ### Getting Started
        1. **Switch to Transform Mode** - Required for dragging
        2. **Click an element** - Select it (see green border)
        3. **Drag anywhere** - Move the element
        4. **Use handles** - Resize by dragging corners
        
        ### Advanced Features
        - **Undo/Redo** - Fix mistakes with ↩️/↪️ buttons
        - **Snap to Grid** - Align objects precisely
        - **Lock Elements** - Prevent accidental moves
        - **Alignment Guides** - Visual helpers for positioning
        
        ### Tips
        ✅ Lock important elements while editing others  
        ✅ Use undo/redo to experiment freely  
        ✅ Enable snap-to-grid for precise layouts  
        ✅ Group related elements for batch moves  
        
        ### Keyboard Shortcuts (Coming Soon)
        - `Ctrl+Z` - Undo
        - `Ctrl+Y` - Redo
        - `Del` - Delete selected
        - `Ctrl+G` - Group elements
        """)


if __name__ == "__main__":
    # Test the enhancer
    enhancer = DragDropEnhancer(key_prefix="test_")
    enhancer.init_drag_state()
    
    # Create test object
    test_obj = enhancer.create_enhanced_object(
        "company_name", "Company Name", (50, 50), (150, 30), "#0000FF"
    )
    
    print("✅ Enhanced object created:")
    print(json.dumps(test_obj, indent=2))
    
    # Test snap to grid
    snapped = enhancer.snap_position((47, 52))
    print(f"\n✅ Position (47, 52) snapped to grid: {snapped}")
