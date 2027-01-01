"""Portrait de la race Slime seul ; le dessin est dans slime_icones.py. usage : python slime_portrait.py <dossier images/ui/mod> [...]"""
import sys
from slime_icones import PORTRAIT, dessin, double
if __name__ == "__main__":
    for d in sys.argv[1:]: double(dessin(PORTRAIT, 16)).save(d + "/slime.png")
