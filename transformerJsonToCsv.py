# -*- coding: utf-8 -*-
"""
Created on Sun Dec 15 17:55:29 2024

@author: Ordi
"""

import json
import csv
import re  # permet de nettoyer et formater les numeros de telephones
from datetime import datetime
from bs4 import BeautifulSoup  # librairie qui permet de lire les informations d'une page html
import warnings

# Désactiver les avertissements spécifiques de BeautifulSoup
warnings.filterwarnings("ignore", category=UserWarning, module="bs4")

# Étape 1 : Définir les chemins des fichiers
chemin_json = "que-faire-a-paris-.json"
chemin_csv = "evenements_paris_complet.csv"

# Colonnes du fichier CSV (sans Mots clés et Nom du contact)
entetes_csv = [
    'ID', 'URL', 'Titre', 'Chapeau', 'Description', 'Date de début', 'Heure de début',
    'Date de fin', 'Heure de fin', 'Nom du lieu', 'Adresse du lieu', 'Code Postal', 'Ville',
    'Coordonnées géographiques', 'Accès PMR', 'Accès mal voyant', 'Accès mal entendant',
    'Transport', 'Téléphone de contact', 'Email de contact', 'Url de contact',
    'Type d’accès', 'Détail du prix', 'URL de l’image de couverture']

# Fonction qui permet de nettoyer les balises HTML dans le texte
def enlever_html(texte_brut):
    if texte_brut and isinstance(texte_brut, str) and ('<' in texte_brut and '>' in texte_brut):
        return BeautifulSoup(texte_brut, 'html.parser').get_text()
    return texte_brut

# Fonction pour formater les numéros de téléphone au format français
def convertir_telephone(telephone):
    """Convertir un numéro de téléphone en format standard français."""
    if not telephone or not isinstance(telephone, str):
        return "Non renseigné"
    # Nettoyer le numéro pour enlever les caractères non numériques sauf '+'
    telephone = re.sub(r"[^\d+]", "", telephone)
    # Si le numéro commence par +33, remplacer par 0
    if telephone.startswith("+33"):
        telephone = telephone.replace("+33", "0")
    # Vérifier que le numéro est valide
    if len(telephone) == 10 and telephone.startswith("0"):
        return " ".join([telephone[i:i+2] for i in range(0, len(telephone), 2)])
    return "Non valide"

# Fonction pour formater la date et l'heure au format français
def transformer_date(date_str):
    """Convertir une date au format ISO en format français."""
    if not date_str:
        return 'Non renseigné', 'Non renseigné'
    try:
        date_obj = datetime.strptime(date_str, '%Y-%m-%dT%H:%M:%S%z')
        date_formatee = date_obj.strftime('%d/%m/%Y')  # Format date
        heure_formatee = date_obj.strftime('%H:%M')    # Format heure
        return date_formatee, heure_formatee
    except ValueError:
        return 'Non renseigné', 'Non renseigné'

# Fonction pour séparer le code postal et la ville, et vérifier que le code postal est numérique
def separer_code_postal_ville(code_postal_ville):
    if not code_postal_ville:
        return 'Non renseigné', 'Non renseigné'
    
    # Vérification du format du code postal et ville
    print(f"Débogage : Valeur de code_postal_ville : {code_postal_ville}")
    
    # On tente de séparer la chaîne en code postal et ville
    parts = code_postal_ville.split(' ', 1)  # Séparer à partir du premier espace
    if len(parts) == 2:
        # Vérifier que la première partie est bien un code postal numérique
        code_postal = parts[0] if parts[0].isdigit() else 'Non renseigné'
        ville = parts[1]
        print(f"Débogage : Code postal = {code_postal} , Ville = {ville}")
        return code_postal, ville
    
    # Si pas de séparation trouvée, retourner ce qui est trouvé comme code postal
    print(f"Débogage : Code postal = {code_postal_ville}, Ville = Non renseignée")
    return 'Non renseigné', 'Non renseigné'

# Fonction pour nettoyer les codes postaux
def nettoyer_code_postal(code_postal):
    """Ne conserver que les chiffres dans le code postal."""
    return ''.join([caractere for caractere in code_postal if caractere.isdigit()])

try:
    # Charger les données depuis le fichier JSON
    with open(chemin_json, encoding='utf-8-sig') as fichier:
        event = json.load(fichier)  # permet de convertir un fichier json en un object python
    
    # Créer le fichier CSV
    with open(chemin_csv, mode='w', newline='', encoding='utf-8-sig') as sortie:
        write = csv.writer(sortie, delimiter=';')
        
        # Écrire les entêtes dans le fichier CSV
        write.writerow(entetes_csv)

        # Parcourir les événements et extraire les informations
        for evenement in event:
            id_event = evenement.get('id', 'Non renseigné')
            url_event = evenement.get('url', 'Non renseigné')
            titre_event = evenement.get('title', 'Non renseigné')
            chapeau_event = evenement.get('lead_text', 'Non renseigné')
            description_event = evenement.get('description', 'Non renseigné')
            
            # Nettoyer la description des balises HTML
            description_event = enlever_html(description_event)

            # Gestion des dates et heures
            date_debut_event, heure_debut_event = transformer_date(evenement.get('date_start', ''))
            date_fin_event, heure_fin_event = transformer_date(evenement.get('date_end', ''))

            # Champs relatifs au lieu
            lieu_nom = evenement.get('address_name', 'Non renseigné')
            lieu_adresse = evenement.get('address_street', 'Non renseigné')
            lieu_code_postal = evenement.get('address_zipcode', 'Non renseigné')
            lieu_ville = evenement.get('address_city', 'Non renseigné')
            lieu_coord_geo = evenement.get('geo_coordinates', 'Non renseigné')

            # Autres informations
            acces_pmr_event = evenement.get('accessibility', {}).get('wheelchair', 'Non renseigné')
            acces_voyant_event = evenement.get('accessibility', {}).get('visual', 'Non renseigné')
            acces_entendant_event = evenement.get('accessibility', {}).get('hearing', 'Non renseigné')
            transport_event = evenement.get('transport', 'Non renseigné')
            
            # Nettoyer le champ "Transport" des balises HTML
            transport_event = enlever_html(transport_event)

            # Informations de contact
            telephone_event = convertir_telephone(evenement.get('contact_phone', 'Non renseigné'))
            email_event = evenement.get('contact_email', 'Non renseigné')
            url_contact_event = evenement.get('contact_url', 'Non renseigné')

            type_acces_event = evenement.get('access_type', 'Non renseigné')
            prix_event = evenement.get('price_detail', 'Non renseigné')

            # Nettoyer le prix pour enlever les balises HTML
            prix_event = enlever_html(prix_event)

            url_image_event = evenement.get('cover_url', 'Non renseigné')

            # Séparer le code postal et la ville
            lieu_code_postal, lieu_ville = separer_code_postal_ville(lieu_code_postal)
            lieu_code_postal = nettoyer_code_postal(lieu_code_postal)  # Nettoyer le code postal

            # Écrire les données dans le fichier CSV
            write.writerow([
                id_event, url_event, titre_event, chapeau_event, description_event, date_debut_event, heure_debut_event,
                date_fin_event, heure_fin_event, lieu_nom, lieu_adresse, lieu_code_postal, lieu_ville, lieu_coord_geo,
                acces_pmr_event, acces_voyant_event, acces_entendant_event, transport_event,
                telephone_event, email_event, url_contact_event, type_acces_event, prix_event, url_image_event
            ])

    print(f"Le fichier CSV a été généré avec succès : {chemin_csv}")

except FileNotFoundError:
    print(f"Erreur : Le fichier JSON {chemin_json} est introuvable.")
except json.JSONDecodeError:
    print(f"Erreur : Le fichier {chemin_json} n'est pas un fichier JSON valide.")
except Exception as e:
    print(f"Une erreur inattendue s'est produite : {e}")
