"""
测试运行桌宠
"""

import sys
from PyQt5.QtWidgets import QApplication
from main import CodeNoNo

def main():
    print("Starting CodeNoNo...")
    app = QApplication(sys.argv)
    app.setApplicationName("CodeNoNo")

    print("Creating pet...")
    pet = CodeNoNo()

    print("Showing pet...")
    pet.show()
    pet.raise_()

    print("Pet is running! Close the window to exit.")
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
