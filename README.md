chesstics

a blind chess game where you play from memory and use sonar to find nearby enemy pieces

i made this to turn a regular chess match into a memory challenge and to build the game one feature at a time

how to play

you play white and chesstics plays black
enter moves with chess notation like e4 or nf3
use scan e4 to inspect a square
type help during a game to see the other commands

play the linux version

download chesstics linux x86 64 tar gz from the github releases page
extract it and open a terminal in the extracted folder
run the game with

```sh
./chesstics
```

this build is for 64 bit x86 linux systems that use glibc
game saves and stats go in your user data folder

run from source

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

build the linux version

```sh
python -m pip install -r requirements-dev.txt
./build_linux.sh
```

the game screenshot

![chesstics running in a terminal](assets/chesstics-screenshot.png)

ai note

i used ai help to debug polish and package parts of the game
