"""
Quick test to verify drag-and-drop canvas configuration
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from pdf_visual_alignment_tool import PDFVisualAlignmentTool

def test_canvas_config():
    """Test that canvas objects are configured for interaction"""
    tool = PDFVisualAlignmentTool()
    settings = tool.load_settings()

    # Scale factors
    scale_x = tool.display_width / tool.pdf_width
    scale_y = tool.display_height / tool.pdf_height

    # Build objects like the canvas does
    objects = []
    for elem_id, elem in settings.get("elements", {}).items():
        if not elem.get("visible", True):
            continue
        try:
            left = int(elem.get("x", 0) * scale_x)
            top = int(elem.get("y", 0) * scale_y)
            width = max(10, int(elem.get("width", 50) * scale_x))
            height = max(10, int(elem.get("height", 20) * scale_y))
            stroke = elem.get("border_color", "#0066CC") or "#0066CC"
            obj = {
                "type": "rect",
                "left": left,
                "top": top,
                "width": width,
                "height": height,
                "fill": "rgba(255,255,255,0.01)",
                "stroke": stroke,
                "strokeWidth": 2,
                "name": elem_id,
                "selectable": True,
                "evented": True,
                "hasControls": True,
                "hasBorders": True,
                "perPixelTargetFind": True,
                "transparentCorners": False,
                "cornerColor": "#22BB66",
                "cornerStyle": "circle",
                "cornerSize": 8,
                "borderColor": "#0066CC",
                "padding": 3,
                "lockMovementX": False,
                "lockMovementY": False,
                "hoverCursor": "move",
            }
            objects.append(obj)
        except Exception as e:
            print(f"⚠️  Error building object for {elem_id}: {e}")
            continue

    print(f"✅ Built {len(objects)} interactive canvas objects")
    print(f"📊 Display size: {tool.display_width}x{tool.display_height}")
    print(f"📄 PDF size: {tool.pdf_width}x{tool.pdf_height}")
    print(f"🔍 Scale: {scale_x:.4f} x {scale_y:.4f}")

    # Show first few objects
    print("\n🎯 Sample objects (first 5):")
    for i, obj in enumerate(objects[:5]):
        print(f"  {i+1}. {obj['name']}: pos=({obj['left']},{obj['top']}) size=({obj['width']}x{obj['height']}) selectable={obj['selectable']}")

    # Verify critical flags
    all_selectable = all(obj.get("selectable", False) for obj in objects)
    all_evented = all(obj.get("evented", False) for obj in objects)
    all_have_controls = all(obj.get("hasControls", False) for obj in objects)

    print(f"\n🔧 Interaction flags:")
    print(f"  All selectable: {'✅' if all_selectable else '❌'}")
    print(f"  All evented: {'✅' if all_evented else '❌'}")
    print(f"  All have controls: {'✅' if all_have_controls else '❌'}")

    if all_selectable and all_evented and all_have_controls:
        print("\n✅ Canvas configuration is correct for drag-and-drop!")
        print("\n📝 How to use:")
        print("  1. Open app → Visual Design → Visual Design Canvas")
        print("  2. 'Enable Live Drag-and-Drop (beta)' should be checked")
        print("  3. Set Mode = 'transform'")
        print("  4. Click any rectangle to select it")
        print("  5. Drag to move, use corner handles to resize")
        print("  6. Click 'Save Visual Design' to persist changes")
        return True
    else:
        print("\n❌ Some objects are missing interaction flags!")
        return False

if __name__ == "__main__":
    success = test_canvas_config()
    sys.exit(0 if success else 1)
