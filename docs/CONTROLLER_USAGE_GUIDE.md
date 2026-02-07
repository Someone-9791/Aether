# 🎮 Xbox Controller Usage Guide

## Overview
Aether now supports full Xbox controller navigation! Control every aspect of the application using your gamepad.

## Controller Layout

### Mode Switching
- **Back Button** - Toggle between SIDEBAR mode and CONTENT mode
  - **SIDEBAR mode**: D-pad navigates between pages (Dashboard, Cleanup, Network, etc.)
  - **CONTENT mode**: D-pad navigates within the current page content *(Default)*

### Page Navigation
- **LB (Left Bumper)** - Previous page
- **RB (Right Bumper)** - Next page
- **Start Button** - Jump to Settings page

### Content Navigation (CONTENT Mode)
- **D-Pad UP / Left Stick UP** - Navigate up in lists/tables
- **D-Pad DOWN / Left Stick DOWN** - Navigate down in lists/tables
- **D-Pad LEFT / Left Stick LEFT** - Previous tab (within page)
- **D-Pad RIGHT / Left Stick RIGHT** - Next tab (within page)

### Actions
- **A Button** - Confirm/Execute action
  - In Apps: Install/Uninstall selected app
  - Provides haptic feedback
- **B Button** - Cancel/Clear selection
- **Left Trigger (LT)** - Scroll content UP
- **Right Trigger (RT)** - Scroll content DOWN

## Apps Page Controller Support

### Navigation
1. **Switch Tabs**: Press LEFT/RIGHT on D-pad to switch between "Uninstall" and "Install" tabs
2. **Select App**: Press UP/DOWN on D-pad to highlight apps in the list
3. **Scroll**: Use triggers to scroll through long lists

### Actions
- **Uninstall Tab**:
  - Navigate to an app with UP/DOWN
  - Press **A button** to uninstall
  - Press **B button** to clear selection
  
- **Install Tab**:
  - Navigate to an app with UP/DOWN
  - Press **A button** to install
  - Press **B button** to clear selection

## Status Bar Info
The status bar shows:
- **Connection status**: 🎮 Controller connected: [Controller Name]
- **Current mode**: Mode: CONTENT or SIDEBAR
- **Controls hint**: LB/RB: Switch pages | Back: Toggle mode

## Haptic Feedback

Different actions provide different rumble patterns:

| Action | Rumble Pattern |
|--------|----------------|
| Page navigation (LB/RB) | Light (60ms, single motor) |
| Tab switch | None |
| Item selection | None |
| Confirm action (A) | Strong (100ms, both motors) |
| Mode toggle (Back) | Medium (150ms, both motors) |
| Sidebar navigation | Light (50ms, left motor) |

## Tips
- **Start in CONTENT mode** by default - you can immediately navigate page content
- **Use LB/RB** for quick page switching without changing modes
- **Back button** toggles modes - watch the status bar for current mode
- **Triggers** work independently of mode - always scroll current page content
- **A button** executes the primary action for whatever is selected

## Troubleshooting

### Controller Not Detected
- Make sure Xbox controller is plugged in before launching Aether
- Check Device Manager for controller drivers
- Try a different USB port

### No Haptic Feedback
- Not all controllers support rumble (e.g., some third-party controllers)
- Check controller batteries if wireless

### Navigation Not Working
- Check status bar - make sure you're in the right mode
- Try pressing Back button to toggle mode
- Restart app with controller connected

## Supported Controllers
- Xbox One Controller ✅
- Xbox Series X|S Controller ✅
- Xbox 360 Controller ✅ (with drivers)
- Generic DirectInput controllers ✅ (may have different button mapping)

## Future Enhancements
- Visual highlight of selected item
- On-screen button prompts
- Configurable button mapping
- Support for multiple controllers
- Controller-friendly UI elements

---

**Enjoy gaming-style control of your system optimizer!** 🎮
