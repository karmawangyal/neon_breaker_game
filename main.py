import tkinter as tk

from config import MIN_LEVEL
from game import NeonBlockBreakerGame


def main(start_level: int = MIN_LEVEL) -> None:
    root = tk.Tk()
    NeonBlockBreakerGame(root, start_level=start_level)
    root.mainloop()


if __name__ == "__main__":
    main(start_level=MIN_LEVEL)