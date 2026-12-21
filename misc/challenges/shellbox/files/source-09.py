# Principe (voir solve.py pour la version complète)
# 1. On extrait les contours du glyphe 'X' de la police signal.
# 2. On regroupe les contours qui se chevauchent en x : chaque groupe = un caractère.
# 3. Pour chaque groupe, on compare l'ensemble des points (relatifs à x_min)
#    à ceux des glyphes de DejaVuSans.ttf.
# 4. On lit le caractère correspondant dans la cmap.
