import os
import sys

titolo = os.environ.get("APP_TITOLO", "Titolo di default")
autore = os.environ.get("AUTORE_IMMAGINE", "Me")
argomenti = sys.argv[1:]

print("===================================================")
print(f"{titolo}")
print(f"Autore: {autore}")
print(f"Cartella: {os.getcwd()}")
print(f"User ID: {os.getuid()}")
print(f"Argomenti: {argomenti}")
print("===================================================")
