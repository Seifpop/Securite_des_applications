# On part d'une image officielle qui contient déjà Python
FROM python:3.13-slim

WORKDIR /app

# Installer les bibliothèques de l'application
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copier l'application
COPY app/ .

# Ne pas lancer l'application avec le compte administrateur
RUN useradd --create-home shop
USER shop

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

# --reload : l'application redémarre toute seule quand on modifie son code
CMD ["flask", "run", "--host", "0.0.0.0", "--port", "5000", "--reload"]
