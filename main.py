import ctypes
import os
import warnings
import numpy as np

# Suppress scipy/numpy integration warnings
warnings.filterwarnings("ignore", message=".*filtfilt.*")
warnings.filterwarnings("ignore", message=".*rfft.*")
warnings.filterwarnings("ignore", category=np.ComplexWarning)

from ui.controller import UIController


def minimize_console():
    """Minimizes the background Windows terminal on launch."""
    if os.name == "nt":
        ctypes.windll.user32.ShowWindow(ctypes.windll.kernel32.GetConsoleWindow(), 6)


def main():
    print("Mastering Program Initializing...")
    minimize_console()
    controller = UIController()
    controller.run()


if __name__ == "__main__":
    main()
