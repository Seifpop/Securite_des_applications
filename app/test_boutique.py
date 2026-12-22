"""Les tests de la boutique ShopVuln.

Rangé dans le dossier « app », à côté de app.py.
À lancer depuis le dossier shopvuln-jour3 :

    docker compose exec web python -m unittest -v test_boutique

Ces tests utilisent une base à part : la boutique ouverte dans le navigateur n'est pas touchée.
"""
import os
import tempfile
import unittest

os.environ["SHOPVULN_DATA"] = tempfile.mkdtemp()  # une base neuve, juste pour les tests

from app import app

PASSWORD = "alice123"


def entrer(identifiant, mot_de_passe):
    """Ouvre un petit navigateur automatique et se connecte."""
    client = app.test_client()
    reponse = client.post("/login", data={"username": identifiant, "password": mot_de_passe})
    return client, reponse


class TestBoutique(unittest.TestCase):

    def test_accueil(self):
        """L'accueil s'affiche"""
        client = app.test_client()
        self.assertEqual(client.get("/").status_code, 200)

    def test_connexion(self):
        """Alice se connecte avec son mot de passe"""
        client, reponse = entrer("alice", PASSWORD)
        self.assertIn("Bienvenue alice", client.get("/profile").text)

    def test_mauvais_mot_de_passe(self):
        """Un mauvais mot de passe est refusé"""
        client, reponse = entrer("alice", "mauvais")
        self.assertEqual(reponse.status_code, 401)

    def test_sa_commande(self):
        """Alice lit sa commande"""
        client, reponse = entrer("alice", PASSWORD)
        self.assertEqual(client.get("/orders/1").status_code, 200)

    def test_commande_de_bob(self):
        """Alice ne lit pas la commande de Bob"""
        client, reponse = entrer("alice", PASSWORD)
        self.assertEqual(client.get("/orders/2").status_code, 404)

    # --- À vous : ajoutez vos deux tests ici, avec le même décalage ---


if __name__ == "__main__":
    unittest.main()
