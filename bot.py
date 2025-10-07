import lbc
import csv
from datetime import datetime
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import PolynomialFeatures
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from xgboost import XGBRegressor

def main():
    page = 1
    today_str = datetime.now().strftime("%Y_%m_%d")
    
    ads_dict = search_over_all_pages_return_ads_dict()

    #regression(ads_dict)
    #writeCsv(f"car_ads2_{today_str}.csv")

def regression(ads_dict):
    df = pd.DataFrame.from_dict(ads_dict)
    nbAds = len(df)
    if nbAds == 0:
        print("DataFrame vide")
        return None

    print(df.head())
    
    # Encodage variables
    df['is_import'] = df['is_import'].map({"true":1, "false":0, True:1, False:0}).fillna(0)
    df['Energy'] = df['Energy'].apply(encode_energy)
    df['Gearbox'] = df['Gearbox'].map({'Manuelle': 0, 'Automatique': 1}).fillna(0)
    df['SellerType'] = df['SellerType'].map({'Particulier': 0, 'Pro': 1}).fillna(0)

    # Conversion explicite en numérique pour XGBoost
    df['Year'] = pd.to_numeric(df['Year'], errors='coerce').fillna(0).astype(int)
    df['Generation'] = pd.to_numeric(df['Generation'], errors='coerce').fillna(0).astype(int)
    df['Energy'] = pd.to_numeric(df['Energy'], errors='coerce').fillna(4).astype(int) 
    df['Kilometers'] = pd.to_numeric(df['Kilometers'], errors='coerce').fillna(0).astype(int)
    df['Gearbox'] = pd.to_numeric(df['Gearbox'], errors='coerce').fillna(0).astype(int)
    df['SellerType'] = pd.to_numeric(df['SellerType'], errors='coerce').fillna(0).astype(int)
    df['is_import'] = pd.to_numeric(df['is_import'], errors='coerce').fillna(0).astype(int)

    print(df.head())
    print("total results:", str(nbAds))

    features = ['Year', 'Generation', 'Energy', 'Kilometers', 'Gearbox', 'SellerType']
    X = df[features]
    y = df['Price']

    # --- Modèle Random Forest ---
    print("\nTraining Random Forest Regressor...")
    model_rf = RandomForestRegressor(n_estimators=100, random_state=42)
    model_rf.fit(X, y)
    y_pred_rf = model_rf.predict(X)
    mae_pct_rf = (abs(y - y_pred_rf) / y.replace(0,1)).mean() * 100
    print(f"Random Forest MAE %: {mae_pct_rf:.2f}%")

    # --- Modèle Gradient Boosting ---
    print("\nTraining Gradient Boosting Regressor...")
    model_gb = GradientBoostingRegressor(n_estimators=100, random_state=42)
    model_gb.fit(X, y)
    y_pred_gb = model_gb.predict(X)
    mae_pct_gb = (abs(y - y_pred_gb) / y.replace(0,1)).mean() * 100
    print(f"Gradient Boosting MAE %: {mae_pct_gb:.2f}%")

    # --- Modèle XGBoost Regressor ---
    print("\nTraining XGBoost Regressor...")
    model_xgb = XGBRegressor(
        objective='reg:squarederror',
        n_estimators=200,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        verbosity=0
    )
    model_xgb.fit(X, y)
    y_pred_xgb = model_xgb.predict(X)
    mae_pct_xgb = (abs(y - y_pred_xgb) / y.replace(0,1)).mean() * 100
    print(f"XGBoost MAE %: {mae_pct_xgb:.2f}%")

    # Calcul de la moyenne des erreurs entre prix réel et prix prédit
    df['pred_rf'] = y_pred_rf
    df['pred_gb'] = y_pred_gb
    df['pred_xgb'] = y_pred_xgb

    # Calcul de l'erreur pour chaque modèle
    df['erreur_rf'] = df['Price'] - df['pred_rf']
    df['erreur_gb'] = df['Price'] - df['pred_gb']
    df['erreur_xgb'] = df['Price'] - df['pred_xgb']

    # Calcul de la moyenne de ces erreurs
    df['moyenne_erreur'] = (df['erreur_rf'] + df['erreur_gb'] + df['erreur_xgb']) / 3

    # Tri pour obtenir les 10 plus sous-évaluées
    _10_voitures_pas_cher = df.sort_values(by='moyenne_erreur').head(10)

    print("\nLes 10 voitures anormalement pas chères selon la moyenne des modèles :")
    print(_10_voitures_pas_cher[['Price', 'pred_rf', 'pred_gb', 'pred_xgb', 'moyenne_erreur']])

    # Optionnel : Retourner les modèles pour usage futur
    return {
        'random_forest': model_rf,
        'gradient_boosting': model_gb,
        'xgboost': model_xgb
    }

def get_attribute_value(ad, key):
    for attr in ad.attributes:
        if attr.key == key:
            return attr.value_label or attr.value
    return None

def fuel_type_to_int(fuel_type):
    mapping = {
        'Essence': 1,
        'Hybride': 2,
        'Diesel': 3,
        # Add other types if needed
    }
    # Normalize and map
    if fuel_type:
        fuel_type_norm = fuel_type.strip().capitalize()
        return mapping.get(fuel_type_norm, 0)
    return 0

def clean_kilometers(km_str):
    if km_str:
        # Remove " km" and convert to int
        return int(km_str.replace(' km', '').replace(',', '').strip())
    return 0

def get_generation(year):
    try:
        y = int(year)
        if 1999 <= y <= 2005:
            return 1
        elif 2015 <= y <= 2022:
            return 2
        elif y >= 2023:
            return 3
        else:
            return 0  # hors période connue
    except:
        return 0

def writeCsv(csv_filename):
    ads_dict = search_over_all_pages_return_ads_dict()
    keys = list(ads_dict.keys())
    n = len(ads_dict[keys[0]])  # nombre d'annonces

    with open(csv_filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file, lineterminator='\n')

        writer.writerow(keys)  # écrire les en-têtes       
     
        for i in range(n):              
            row = [ads_dict[key][i] for key in keys]
            writer.writerow(row)

    print(f"Data successfully written to {csv_filename}")   

def searchPageX(pageNumber):
    client = lbc.Client()
    result = client.search(
        category=lbc.Category.VEHICULES,
        u_car_brand=["HONDA"],
        u_car_model=["HONDA_HR-V"],
        sort=lbc.Sort.EXPENSIVE,
        ad_type=lbc.AdType.OFFER,
        limit=100,
        page=pageNumber
    )
    return result

def adAttributeDict(ad, forCsv:bool=True):
    brand = get_attribute_value(ad, 'u_car_brand') or get_attribute_value(ad, 'brand')
    model = get_attribute_value(ad, 'u_car_model') or get_attribute_value(ad, 'model')
    year = get_attribute_value(ad, 'regdate')
    issuance_date = get_attribute_value(ad, 'issuance_date')
    generation = get_generation(year)
    energy_str = get_attribute_value(ad, 'fuel')
    kilometers_str = get_attribute_value(ad, 'mileage')
    is_import = get_attribute_value(ad, 'is_import')
    kilometers = clean_kilometers(kilometers_str)
    gearbox_str = get_attribute_value(ad, 'gearbox')
    seller_sector = get_attribute_value(ad, 'activity_sector')
    car_version = get_attribute_value(ad, 'u_car_version') # this contain the gamme of the car model
    seller_type = "Pro" if seller_sector == '1' else "Particulier"
    price = ad.price
    subject = ad.subject

    if forCsv:
        return {"Brand": brand, "Model": model, "Year": year, "is_import": is_import, "Generation": generation, "Energy": energy_str, "Kilometers": kilometers,
                "Gearbox": gearbox_str, "SellerType": seller_type, "Price": price}
    else:
        return {"Brand": brand, "Model": model, "Year": year,  "Generation": generation,
                "Energy": energy_str, "Kilometers": kilometers_str, "Kilometers_value": kilometers,
                "Gearbox": gearbox_str, "Activity Sector": seller_sector, "SellerType": seller_type,"Price": price,
                "Subject": subject }
    
def encode_energy(e):
    if e == 'Essence':
        return 0
    elif e == 'Hybride':
        return 1
    elif e == 'Diesel':
        return 3
    else:
        return 4  # Autre


def search_over_all_pages_return_ads_dict():
    first_result = searchPageX(1)
    if not first_result.ads:
        return {}
    
    #set dict keys with keys (.keys()) du premier resultat ([0]) de la premiere page (first_result) de la recherche
    ads_dict = {key: [] for key in adAttributeDict(first_result.ads[0]).keys()}

    page = 1

    while True:
        if page == 1:
            result = first_result
        else:
            result = searchPageX(page)

        if not result.ads:
            break

        for ad in result.ads:
            attributes = adAttributeDict(ad)  
            for key in ads_dict.keys():  
                value = attributes.get(key, None)
                ads_dict[key].append(value) 
        page += 1
    return ads_dict

def print_first_five(data):
    if isinstance(data, dict):
        # Dictionnaire de listes
        print("Clés:", list(data.keys()))
        for key, values in data.items():
            print(f"{key} : {values[:5]}")
    elif isinstance(data, list):
        # Liste de dictionnaires
        print("5 premières lignes de la lsite (dictionnaires) :")
        for d in data[:5]:
            print( d)
    else:
        print("Format de données non supporté") 

if __name__ == "__main__":
    main()


'''
location = lbc.City( 
    lat=48.85994982004764,
    lng=2.33801967847424,
    radius=10_000, # 10 km
    city="Paris"
)
'''

'''
attributes = [
    {"key": "activity_sector", "label": "Secteur d'activité", "description": "1=Pro, 0=Particulier (à vérifier)"},
    {"key": "brand", "label": "Marque", "description": "Marque du véhicule"},
    {"key": "model", "label": "Modèle", "description": "Modèle du véhicule"},
    {"key": "u_car_brand", "label": "Marque (standardisée)", "description": "Version standardisée de la marque"},
    {"key": "u_car_model", "label": "Modèle (standardisé)", "description": "Version standardisée du modèle"},
    {"key": "regdate", "label": "Année modèle", "description": "Année de fabrication"},
    {"key": "mileage", "label": "Kilométrage", "description": "Kilométrage (nombre en km)"},
    {"key": "fuel", "label": "Énergie", "description": "Type de carburant : essence, diesel, hybride..."},
    {"key": "gearbox", "label": "Boîte de vitesse", "description": "Type de boîte de vitesse"},
    {"key": "doors", "label": "Nombre de portes", "description": "Nombre de portes"},
    {"key": "seats", "label": "Nombre de place(s)", "description": "Nombre de places assises"},
    {"key": "u_car_version", "label": "Version constructeur", "description": "Version/composition exacte du véhicule"},
    {"key": "issuance_date", "label": "1ère mise en circulation", "description": "Date de première mise en circulation"},
    {"key": "vehicle_type", "label": "Type de véhicule", "description": "Catégorie/type comme SUV, 4x4, berline..."},
    {"key": "vehicle_interior_specs", "label": "Équipements", "description": "Liste des équipements intérieurs"},
    {"key": "vehicule_color", "label": "Couleur", "description": "Couleur extérieure"},
    {"key": "critair", "label": "Crit'Air", "description": "Classe environnementale Crit'Air"},
    {"key": "horsepower", "label": "Puissance fiscale", "description": "Puissance fiscale en CV"},
    {"key": "horse_power_din", "label": "Puissance DIN", "description": "Puissance DIN en chevaux"},
    {"key": "vehicle_vsp", "label": "Permis", "description": "Type de permis nécessaire"},
    {"key": "store_name", "label": "Nom vendeur", "description": "Nom du vendeur professionnel"},
    {"key": "is_import", "label": "Import", "description": "Indique si le véhicule est importé"},
    {"key": "vehicle_history_report_status", "label": "Rapport historique", "description": "Statut du rapport d’historique du véhicule"},
    {"key": "spare_parts_availability", "label": "Disponibilité pièces", "description": "Durée de disponibilité des pièces détachées"},
    {"key": "licence_plate_available", "label": "Plaque d’immatriculation", "description": "Si la plaque est disponible"},
    # ... ajoutez d'autres au besoin
]

    linkHonda = "https://www.leboncoin.fr/recherche?category=2&mileage=10000-70000&regdate=2010-2025&price=1000-18000&gearbox=1&u_car_brand=HONDA&u_car_model=HONDA_HR-V&fuel=1&sort=time&order=desc"

    resultWLink = client.search(
        url=linkHonda,
        limit=35
    )

    # Existing searches
    resultUsingAPIFilter = client.search(
        text="",
        #locations=[location],
        page=1,
        limit=35,
        sort=lbc.Sort.NEWEST,
        ad_type=lbc.AdType.OFFER,
        category=lbc.Category.VEHICULES,
        u_car_brand=["HONDA"],
        u_car_model=["HONDA_HR-V"],
    )

'''
