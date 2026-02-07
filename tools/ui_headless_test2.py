# Headless UI test v2 - uses QShowEvent for AppsContent
import sys, traceback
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

try:
    from ui.apps_content import AppsContent
    apps_widget = AppsContent()
    from PySide6.QtGui import QShowEvent
    try:
        apps_widget.showEvent(QShowEvent())
        results['apps_show_event'] = 'ok'
    except Exception as se:
        results['apps_show_event_error'] = str(se)
        traceback.print_exc()
except Exception as e:
    results['apps_error'] = str(e)
    traceback.print_exc()

print('UI_HEADLESS_TEST2_RESULTS:')
for k,v in results.items():
    print(f'{k}: {v}')

sys.exit(0)
