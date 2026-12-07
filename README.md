# chesstics

a blind chess game where you play from memory and use sonar to track nearby enemy pieces

![chesstics running in a terminal](assets/chesstics-screenshot.png)

## what is chesstics

you play chess without a board on screen and keep track of the position in your head
sonar gives you a few hints when you need them and three opponents bring different styles

i made this to turn a regular chess match into a memory challenge and to build the game one feature at a time

## how to play

- you play white and chesstics plays black
- enter moves in standard chess notation like `e4`
- use `scan e4` to check a square and the neighboring enemy pieces
- type `help` during a game to see every command

## download and play

get the [linux x86 64 version](https://github.com/FBIopeningUPP/chesstics/releases/latest) from github releases
download the tar gz archive and extract it
open a terminal in the extracted folder and start the game

```sh
./chesstics
```

the game runs on 64 bit x86 linux systems with glibc
saves and stats go in your user data folder

## run from source

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

## build the linux version

```sh
python -m pip install -r requirements-dev.txt
./build_linux.sh
```

## a quick note

i used ai help for debugging polish and packaging parts of the game
