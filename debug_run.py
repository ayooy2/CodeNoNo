"""
调试运行桌宠
捕获所有异常信息
"""

import sys
import traceback

# 设置异常钩子
def exception_hook(exctype, value, tb):
    print('='*60)
    print('Unhandled exception:')
    traceback.print_exception(exctype, value, tb)
    print('='*60)
    sys.exit(1)

sys.excepthook = exception_hook

print("Starting CodeNoNo...", flush=True)

try:
    from PyQt5.QtWidgets import QApplication
    from main import CodeNoNo

    print("Imports OK", flush=True)

    app = QApplication(sys.argv)
    app.setApplicationName("CodeNoNo")

    print("Creating pet...", flush=True)
    pet = CodeNoNo()

    print("Showing pet...", flush=True)
    pet.show()
    pet.raise_()

    print("Entering event loop...", flush=True)
    sys.exit(app.exec_())

except Exception as e:
    print(f"EXCEPTION: {e}", flush=True)
    traceback.print_exc()
    sys.exit(1)
