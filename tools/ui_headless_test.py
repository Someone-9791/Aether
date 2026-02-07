# Headless UI test for Aether
# Run this from project root as: cd src/aether ; python ../tools/ui_headless_test.py
import sys
import traceback
sys.path.insert(0, '.')

from PySide6.QtWidgets import QApplication

results = {}

try:
    app = QApplication([])
    results['app_created'] = True
except Exception as e:
    results['app_created'] = False
    results['app_error'] = str(e)
    traceback.print_exc()

# Test ModernTweaksContent
try:
    from ui.tweaks_content import ModernTweaksContent
    tweaks_widget = ModernTweaksContent()
    # load_tweaks is called in __init__, but call again to capture exceptions
    tweaks_widget.load_tweaks()
    results['tweaks_loaded'] = len(tweaks_widget.all_tweaks)
except Exception as e:
    results['tweaks_error'] = str(e)
    traceback.print_exc()

# Test AppsContent
try:
    from ui.apps_content import AppsContent
    apps_widget = AppsContent()
    # Simulate showEvent to trigger refresh logic
    from PySide6.QtCore import QEvent
    try:
        apps_widget.showEvent(QEvent(QEvent.Show))
        results['apps_show_event'] = 'ok'
    except Exception as se:
        results['apps_show_event_error'] = str(se)
        traceback.print_exc()
except Exception as e:
    results['apps_error'] = str(e)
    traceback.print_exc()

print('UI_HEADLESS_TEST_RESULTS:')
for k,v in results.items():
    print(f'{k}: {v}')

# Clean exit
sys.exit(0)
