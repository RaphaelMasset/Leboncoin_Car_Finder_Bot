import os
import lbc
import pandas as pd

AD_FIELDS_AND_ATTRIBUTES=[
    'id',
    'first_publication_date', 
    'category_id',
    'price', 
    'regdate',
    'model',
    'u_car_brand',
    'fuel',
    'mileage',
    'is_import',
    'gearbox',
    'subject',
    'url',
    ]

AD_FIELDS_AND_ATTRIBUTES_INCOMPLETE_OR_USELESS =[
    #99-90%
    'vehicle_type',
    'issuance_date',
    'horsepower',
    'vehicule_color',
    'horse_power_din',
    'u_car_version',
    #less than 90%
    'licence_plate_available',  
    'activity_sector',
    'spare_parts_availability',
    'recent_used_vehicle',
    #less than 70%
    'car_price_min',
    'car_price_max', 
    'critair',  
    'car_price_positioning',
    'has_visibility_option',
    #less than 50%
    'vehicle_history_report_status',
    'old_price',
    'vehicle_damage',
    'u_car_finition',
    'region_id',
    'vehicle_technical_inspection_a',
    #less than 10%data
    #'rating_score',    
    #'rating_count',    
    #'vehicle_euro_emissions_standard',
    #'car_contract', 
    #'vehicle_battery_state_of_health',
    #'vehicle_battery_state_of_health_date',  

    #useless?????
    #'vehicle_specifications',#usually empty  
    #'brand',#usually filled with leboncoin only 
    #'u_car_model',  #doublon de model
    #'vehicle_interior_specs',#usually empty   
    #'vehicle_upholstery',#usually empty       
    #'favorites',
    #'body',
    #'location',
    #'ad_type', 
]

def collect_all_keys(search_result):
    ad_keys = set()
    ad_attribute_keys = set()
    for ad in search_result.ads:
        # Ad-level keys
        ad_keys.update(ad.__dict__.keys())
        
        # Attributes keys
        if hasattr(ad, 'attributes'):
            for attr in ad.attributes:
                ad_attribute_keys.add(attr.key)
    return [ad_keys, ad_attribute_keys]

def search_page_manually_with_filter(u_car_brand:list[str], u_car_model:list[str], resultLimit=100, pageNumber=1):
    client = lbc.Client()
    result = client.search(
        category=lbc.Category.VEHICULES,
        u_car_brand=u_car_brand,
        u_car_model=u_car_model,
        sort=lbc.Sort.NEWEST,
        ad_type=lbc.AdType.OFFER,
        limit=resultLimit,
        page=pageNumber
    )
    return result

def search_page_with_link(link, resultLimit=100, pageNumber=1):
    client = lbc.Client()
    result = client.search(
        url=link,
        limit=resultLimit,
        page=pageNumber
    )
    return result

def append_new_ads_to_csv(new_df, csv_path='searchData/output_ALL.csv', key='id'):
    # make the dir using directory part of the given path e.g. "searchData/", if it exist skip creating
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)

    if os.path.exists(csv_path):
        existing_df = pd.read_csv(csv_path)
        #if the file exist load it into a dataframe
        existing_ids = set(existing_df[key].astype(str))
        
        #The ~ operator inverts the boolean Series to exclude rows wother keys already in existing_ids
        filtered_df = new_df[~new_df[key].astype(str).isin(existing_ids)]
        #if there is new data to append
        if not filtered_df.empty:
            #dont append a header to the csv file
            filtered_df.to_csv(csv_path, mode='a', header=False, index=False)
            print(f"Appended {len(filtered_df)} new rows to {csv_path}")
            #print(filtered_df.head(10))
            return len(filtered_df)
        else:
            print("No new rows to append.")
            return 0
    else:
        # If file does not exist, write full data with header
        new_df.to_csv(csv_path, index=False)
        print(f"Created new file and saved {len(new_df)} rows to {csv_path}")
        return len(new_df) 

def clean_collumns(csv_path):
    
    df = pd.read_csv(csv_path)
    '''total_rows = len(df)
    non_null_counts = df.count()
    percentage_non_null = (non_null_counts / total_rows) * 100

    print(percentage_non_null)'''

    

    # Drop columns where all values are NaN
    df_cleaned = df.drop('u_car_model',axis=1)

    # Save the cleaned DataFrame back to CSV
    df_cleaned.to_csv('searchData/output_ALL.csv', index=False)


    #df_cleaned = df.dropna(axis=1, how='all')
    #return df_cleaned
'''
ID	Label	Region Code
1	Alsace	alsace
2	Aquitaine	aquitaine
3	Auvergne	auvergne
4	Basse-Normandie	basse_normandie
5	Bourgogne	bourgogne
6	Bretagne	bretagne
7	Centre	centre
8	Champagne-Ardenne	champagne_ardenne
9	Corse	corse
10	Franche-Comté	franche_comte
11	Haute-Normandie	haute_normandie
12	Ile-de-France	ile_de_france
13	Languedoc-Roussillon	languedoc_roussillon
14	Limousin	limousin
15	Lorraine	lorence
16	Midi-Pyrénées	midi_pyrenees
17	Nord-Pas-de-Calais	nord_pas_de_calais
18	Pays de la Loire	pays_de_la_loire
19	Picardie	picardie
20	Poitou-Charentes	poitou_charentes
21	Provence-Alpes-Côte d'Azur	provence_alpes_cote_d_azur
22	Rhône-Alpes	rhone_alpes
23	Guadeloupe	guadeloupe
24	Martinique	martinique
25	Guyane	guyane
26	Réunion	reunion


'''
'''
#LeboncoinLinks

DUSTER_2019 = "https://www.leboncoin.fr/recherche?category=2&regdate=2019-max&price=1000-max&u_car_brand=DACIA&u_car_model=DACIA_Duster&sort=time&order=desc"
JAP_HYBRIDE_2012 = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&price=1000-max&u_car_brand=HONDA,TOYOTA,LEXUS,MAZDA,HYUNDAI&u_car_model=HONDA_CR-V,HONDA_HR-V,TOYOTA_Corolla,MAZDA_CX-30,LEXUS_NX,TOYOTA_RAV4,HYUNDAI_Kona,HYUNDAI_Tucson&fuel=8,6&sort=price&order=asc"
#JAP_HYBRIDE_2012_TOYOTALESS = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&u_car_brand=HONDA,LEXUS,MAZDA,HYUNDAI&u_car_model=HONDA_CR-V,HONDA_HR-V,MAZDA_CX-30,LEXUS_NX,HYUNDAI_Kona,HYUNDAI_Tucson&fuel=8,6&sort=price&order=asc"
JAP_ESSENCE_2012 = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&u_car_brand=HONDA,TOYOTA,LEXUS,MAZDA,HYUNDAI&fuel=1&u_car_model=HONDA_CR-V,HONDA_HR-V,TOYOTA_Corolla,MAZDA_CX-30,LEXUS_NX,TOYOTA_RAV4,HYUNDAI_Kona,HYUNDAI_Tucson&sort=price&order=asc"
CRV2012 = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&u_car_brand=HONDA&fuel=1,2&u_car_model=HONDA_CR-V&sort=price&order=asc"
HRV3 = "https://www.leboncoin.fr/recherche?category=2&regdate=2021-max&u_car_brand=HONDA&u_car_model=HONDA_HR-V&fuel=6"
HRV2 = "https://www.leboncoin.fr/recherche?category=2&regdate=2010-2025&u_car_brand=HONDA&u_car_model=HONDA_HR-V&fuel=1,2"
ALL_DusterLess = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&price=1000-max&u_car_brand=HONDA,TOYOTA,LEXUS,MAZDA,KIA,HYUNDAI&fuel=1,6,8&u_car_model=HONDA_CR-V,HONDA_HR-V,TOYOTA_Corolla,MAZDA_CX-30,LEXUS_NX,TOYOTA_RAV4,KIA_Niro,HYUNDAI_Kona,HYUNDAI_Tucson&sort=time&order=desc"

'''

'''
ADD level keys
[
    'first_publication_date',
    'brand',
    'status',
    'subject',
    'location',
    'ad_type',
    'expiration_date',
    '_user',
    'images',
    '_client',
    'category_id',
    'favorites',
    'price',
    'url',
    'attributes',
    'id',
    'index_date',
    'has_phone',
    '_user_id',
    'category_name',
    'body'
]
'''

'''
Add attribute level keys
[
    'rating_score', Seller or ad rating, if available. Usually for professionals
    'activity_sector',
    'regdate',  #Car registration year.
    'vehicle_history_report_status', (e.g., "available").
    'critair',
    'vehicle_history_report_public_url',  Link
    'store_name',
    'ad_warranty_type',
    'vehicle_is_eligible_p2p',
    'seats',
    'issuance_date',   Date of first issuance of registration document (slightly different from regdate).
    'licence_plate_available',  Boolean if license plate info is shown.
    'model',  Car model name, e.g., "CR-V".
    'vehicle_specifications',
    'custom_ref',
    'vehicle_battery_state_of_health', Battery health percentage (for hybrids/electric)
    'online_store_id',
    'spare_parts_availability',
    'car_price_max',
    'u_car_brand',
    'car_contract',
    'store_logo',
    'recent_used_vehicle',
    'old_price',
    'profile_picture_url',
    'fuel',
    'doors',
    'mileage',
    'vehicle_type',
    'vehicle_technical_inspection_a',
    'argus_object_id',
    'brand',
    'vehicle_available_payment_methods',
    'vehicle_euro_emissions_standard',
    'monthly_payment_price',
    'gearbox',
    'is_import',
    'virtual_tour',
    'car_rotation_delay',
    'u_car_model',
    'rating_count',
    'car_price_min',
    'car_price_positioning',   How the car is priced in the market
    'vehicle_interior_specs',
    'vehicule_color',
    'vehicle_upholstery',
    'horse_power_din',
    'u_car_version',
    'vehicle_vsp',
    'vehicle_damage',
    'u_car_finition',
    'has_visibility_option',
    'vehicle_battery_state_of_health_date',
    'horsepower'
]
'''


'''

Search
 └── ads: List[Ad]
       ├── ad-level fields (id, subject, price, url…)
       └── attributes: List[Attribute]
             ├── key
             └── value

             

Print of a search object

Search(
    total=10211,
    total_all=10211, 
    total_pro=8545, 
    total_private=1666, 
    total_active=0, 
    total_inactive=0, 
    total_shippable=0, 
    max_pages=1750, 
    ads=[
        Ad( ), 
        Ad(body brand  ad_type url price image
            id=3063173565,
            first_publication_date='2025-09-24 00:08:00', 
            expiration_date=None, 
            index_date='2025-09-24 00:08:00', 
            status='active', 
            category_id='2', 
            category_name='Voitures', 
            subject='Toyota Corolla 122h Dynamic MY22', 
            body="Toyota Corolla 122h Dynamic MY22, (Berline), Blanc Pur, 5cv, 5 portes, mise en circulation le 31-01-2022, garantie 36 mois (Label Toyota Occasions 36 mois TFR).\n\n5 places, couleur intérieur : NOIR, longueur : 4,37 mètres, poids en charge 1820 Kg,\nboîte de vitesse : automatique\n\nOPTIONS ET EQUIPEMENTS :\nAudio - Télécommunications\n- 6 Haut parleurs\n- Appel d'Urgence Localisé\n- Commandes du système audio au volant\n- Ecran tactile\n- Fonction MP3\n- Interface Media\n- Kit mains-libres Bluetooth\n- Prise USB\n- Prise auxiliaire de connexion audio\n- Radio\n- Services connectés\n- Système de commande vocale\n\nConduite\n- Aide au démarrage en côte\n- Capteur de luminosité\n- Capteur de pluie\n- Démarrage sans clé\n- Follow me home\n- Limiteur de vitesse\n- Régulateur de vitesse adaptatif\n- Syst. intelligent gestion des cylindres\n\nExtérieur\n- Caméra de recul\n- Feux arrière à LED\n- Feux de jour à LED\n- Filtre à particules\n- Jantes Alu\n- Phares avant LED\n- Poignées ton carrosserie\n- Rétroviseurs dégivrants\n- Rétroviseurs rabattables automatique\n- Rétroviseurs rabattables électriquement\n- Rétroviseurs électriques\n- Système d'éclairage intelligent\n\nIntérieur\n- Accoudoir arrière\n- Accoudoir central AV avec rangement\n- Banquette 60/40\n- Banquette AR rabattable\n- Boite à gants fermée\n- Clim automatique bi-zones\n- Ecran multifonction couleur\n- Filtre à Pollen\n- Fixations Isofix aux places arrières\n- Ordinateur de bord\n- Ouverture des vitres séquentielle\n- Pommeau de levier vitesse en cuir\n- Rétroviseur intérieur électrochrome\n- Siège conducteur réglable en hauteur\n- Siège passager réglable en hauteur\n- Verrouillage centralisé à distance\n- Vitres arrière électriques\n- Vitres avant électriques\n- Volant cuir\n- Volant multifonction\n- Volant réglable en profondeur et hauteur\n\nSécurité\n- ABS\n- AFIL\n- Airbag conducteur\n- Airbag genoux\n- Airbag passager déconnectable\n- Airbags latéraux avant\n- Airbags rideaux AV et AR\n- Antidémarrage électronique\n- Antipatinage\n- Assistance de maintien de trajectoire\n- Contrôle de Traction\n- Contrôle electronique de stabilité\n- Détecteur de sous-gonflage\n- EBD\n- ESP\n- Fonction appel d'urgence\n- Freinage automatique d'urgence\n- Phares antibrouillard\n- Reconnaissance panneaux de signalisation\n- Système de détection de somnolence\n- Système de prévention des collisions\n\nAutres équipements et informations :\n- Blanc Pur\n- Tissu Noir\n\nKilométrage non garanti.\n\nRéférence annonce : 25850", brand='leboncoin', ad_type='offer', url='https://www.leboncoin.fr/ad/voitures/3063173565', 
            price=1.0, 
            images=None, 
            attributes=[
                Attribute(key='activity_sector', key_label=None, value='1', value_label='1', values=['1'], values_label=None, value_label_reader=None, generic=False), 
                Attribute(key='brand', key_label='Marque', value='Toyota', value_label='Toyota', values=['Toyota'], values_label=None, value_label_reader=None, generic=False), 
                Attribute(key='model', key_label='Modèle', value='Corolla', value_label='Corolla', values=['Corolla', 'model_all'], values_label=None, value_label_reader=None, generic=False), 
                Attribute(key='u_car_brand', key_label='Marque', value='TOYOTA', value_label='TOYOTA', values=['TOYOTA'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='u_car_model', key_label='Modèle', value='TOYOTA_Corolla', value_label='Corolla', values=['TOYOTA_Corolla', 'TOYOTA_model_all'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='regdate', key_label='Année modèle', value='2022', value_label='2022', values=['2022'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='mileage', key_label='Kilométrage', value='62950', value_label='62950 km', values=['62950'], values_label=None, value_label_reader='62950 Kilomètres', generic=True), 
                Attribute(key='fuel', key_label='Énergie', value='6', value_label='Hybride', values=['6'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='gearbox', key_label='Boîte de vitesse', value='2', value_label='Automatique', values=['2'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='doors', key_label='Nombre de portes', value='5', value_label='5', values=['5'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='seats', key_label='Nombre de place(s)', value='5', value_label='5', values=['5'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='u_car_version', key_label='Version Constructeur', value='Corolla 122h Dynamic MY22', value_label='Corolla 122h Dynamic MY22', values=['Corolla 122h Dynamic MY22'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='issuance_date', key_label='Date de première mise en circulation', value='01/2022', value_label='01/2022', values=['01/2022'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='vehicle_type', key_label='Type de véhicule', value='berline', value_label='Berline', values=['berline'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='vehicule_color', key_label='Couleur', value='blanc', value_label='Blanc', values=['blanc'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='critair', key_label="Crit'Air", value='1', value_label='1', values=['1le_vsp', key_label='Permis', value='avecpermis', value_label='Avec permis', values=['avecpermis'], values_label=None, value_label_reader=None, generic=True), Attribute(key='recent_used_vehicle', key_label=None, value='false', value_label='false', values=['false'], values_label=None, value_label_reader=None, generic=False), Attribute(key='custom_ref', key_label='Référence', value='25850', value_label='25850', values=['25850'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='is_import', key_label=None, value='true', value_label='true', values=['true'], values_label=None, value_label_reader=None, generic=False), 
                Attribute(key='car_price_min', key_label=None, value='18610', value_label='18610', values=['18610'], values_label=None, value_label_reader=None, generic=False), 
                Attribute(key='car_price_max', key_label=None, value='20570', value_label='20570', values=['20570'], values_label=None, value_label_reader=None, generic=False), 
                Attribute(key='car_price_positioning', key_label=None, value='badge_key_6_5', value_label='Hors marché', values=['badge_key_6_5'], values_label=None, value_label_reader=None, generic=False), 
                Attribute(key='vehicle_history_report_public_url', key_label=None, value='https://autoviza.fr/report/report?uid=363a4a17-f3fd-47f1-a996-457fd99ee265', value_label='https://autoviza.fr/report/report?uid=363a4a17-f3fd-47f1-a996-457fd99ee265', values=['https://autoviza.fr/report/report?uid=363a4a17-f3fd-47f1-a996-457fd99ee265'], values_label=None, value_label_reader=None, generic=False), 
                Attribute(key='vehicle_history_report_status', key_label=None, value='visible', value_label='visible', values=['visible'], values_label=None, value_label_reader=None, generic=False), 
                Attribute(key='argus_object_id', key_label=None, value='2550466', value_label='2550466', values=['2550466'], values_label=None, value_label_reader=None, generic=False), 
                Attribute(key='spare_parts_availability', key_label='Durée de disponibilité des pièces détachées', value='7', value_label='7 ans', values=['7'], values_label=None, value_label_reader=None, generic=True), 
                Attribute(key='licence_plate_available', key_label=None, value='true', value_label='true', values=['true'], values_label=None, value_label_reader=None, generic=False)
            ], 
            location=Location(country_id='FR', region_id='21', region_name="Provence-Alpes-Côte d'Azur", department_id='83', department_name='Var', city_label='Toulon 83100', city='Toulon', zipcode='83100', lat=43.12829, lng=5.97854, source='city', provider='here', is_shape=False), 
            has_phone=True, 
            favorites=None, 
            _client=<lbc.client.Client object at 0x000002304F8F7D90>, 
            _user_id='e72f283a-b7e1-4d30-a51c-d29ae549903c', 
            _user=None
        )
    ]
)

'''

'''
[
    'first_publication_date',
    'subject',
    'location',
    'ad_type', 
    'category_id',
    'favorites',
    'price',
    'url',   
    'id',
    'body'
]
'''

'''
Add attribute level keys
[
    'rating_score',
    'activity_sector',
    'regdate',
    'vehicle_history_report_status',
    'critair',
    'issuance_date',
    'licence_plate_available',
    'model',
    'vehicle_specifications',
    'vehicle_battery_state_of_health',
    'spare_parts_availability',
    'car_price_max',
    'u_car_brand',
    'car_contract',
    'recent_used_vehicle',
    'old_price',
    'fuel',
    'mileage',
    'vehicle_type',
    'vehicle_technical_inspection_a',
    'brand',
    'vehicle_euro_emissions_standard',
    'gearbox',
    'is_import',
    'u_car_model',
    'rating_count',
    'car_price_min',
    'car_price_positioning',
    'vehicle_interior_specs',
    'vehicule_color',
    'vehicle_upholstery',
    'horse_power_din',
    'u_car_version',
    'vehicle_vsp',
    'vehicle_damage',
    'u_car_finition',
    'has_visibility_option',
    'vehicle_battery_state_of_health_date',
    'horsepower'
]

'''