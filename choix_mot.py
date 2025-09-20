from random import choice

with open("dictionnaire.txt", encoding="utf-8") as f:
    tableau_de_mots = [ligne.split(";")[0] for ligne in f]

for mot in tableau_de_mots:
    print(mot)

print("-----------")
print(choice(tableau_de_mots))