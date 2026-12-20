import subprocess
import os

from game import Game

if __name__ == "__main__":
    subprocess.run('cls' if os.name == 'nt' else 'clear', shell=True)
    game = Game()
    game.run()