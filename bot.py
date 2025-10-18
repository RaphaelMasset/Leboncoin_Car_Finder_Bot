from datetime import datetime
import lbc, csv, utils
import pandas as pd
import time
import random
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import root_mean_squared_error
from sklearn.ensemble import RandomForestRegressor
from catboost import CatBoostRegressor
import joblib

#TODO vehicle_damage_major_repairs_needed

today_date = datetime.now().strftime("%Y_%m_%d")

ALL = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&price=1000-max&u_car_brand=HONDA,TOYOTA,LEXUS,MAZDA,KIA,DACIA,HYUNDAI&fuel=1,6,8&u_car_model=HONDA_CR-V,HONDA_HR-V,TOYOTA_Corolla,MAZDA_CX-30,LEXUS_NX,TOYOTA_RAV4,KIA_Niro,DACIA_Duster,HYUNDAI_Kona,HYUNDAI_Tucson&sort=time&order=desc"
#sort=time&order=asc  # sort=price&order=asc
csv_path='searchData/lbc_car_database.csv'

def main():
    reponse = input("Voulez-vous mettre à jour la base de données ? (o/n) : ").strip().lower()
    if reponse in ["o", "oui", "y", "yes"]:
        search_result_dict = search_and_return_dict(ALL)    
        df = pd.DataFrame(search_result_dict)
        utils.append_new_ads_to_csv(df, csv_path=csv_path, key='id')

    df = clean_process_and_shuffle_data()

    reponse = input("Voulez-vous entrainer a nouveau les models de ML ? (o/n) : ").strip().lower()
    if reponse in ["o", "oui", "y", "yes"]:
       train_and_save_models(df)

    find_abnormally_low_prices(df)    

def search_and_return_dict(URL):
    add_dict = {} 
    for key in utils.AD_FIELDS_AND_ATTRIBUTES + utils.AD_FIELDS_AND_ATTRIBUTES_INCOMPLETE_OR_USELESS:
        add_dict[key] = []

    page=1
    #print(add_dict.keys())

    #loop through pages
    while True:
        try:
            searchResultObject = utils.search_page_with_link(URL, resultLimit=100, pageNumber=page)   
            #trying to lure data dome protection
            time.sleep(random.uniform(1, 10))
                
            if not searchResultObject.ads:
                print("__------ No ad found ------__")
                break               
            print(f"--- Page {page} done, {len(searchResultObject.ads)} ads found ---")   
            
            for ad in searchResultObject.ads:     
                for key in add_dict.keys():
                    # 1. Extract ad-level fields dynamically
                    if hasattr(ad, key):              
                        add_dict[key].append(getattr(ad, key))
                    else:
                        val = None
                        # 2. Extract attribute-level fields        
                        for attribute in ad.attributes:
                            if attribute.key == key:
                                val = attribute.value
                                break
                        if key == 'region_id':
                            val = ad.location.region_id
                        add_dict[key].append(val)     
            page+=1
            if page == 2:
                break 
            #page=random.uniform(1, 100)
            
        except Exception as e:
            #still return surrecnt ditionary if error e.g. blocked by datadome
            print(f"Error on page {page}: {e}")
            return add_dict
    return add_dict

def find_abnormally_low_prices(df):
    # Load models
    df_raw = pd.read_csv(csv_path)
    df_raw = df_raw.drop_duplicates()
    df_raw = df_raw.set_index('id')

    lgb_model = lgb.Booster(model_file="model_saves/lightgbm_model.txt")
    rf_model = joblib.load("model_saves/random_forest_model.joblib")
    cb_model = CatBoostRegressor()
    cb_model.load_model("model_saves/catboost_model.cbm")

    X = df.drop(['price', 'subject', 'url', 'u_car_version','region_id'], axis=1)
    y = df['price']

    # Predict with each model
    pred_lgb = lgb_model.predict(X)
    pred_rf = rf_model.predict(X)
    pred_cb = cb_model.predict(X)

    #0.8 will result in roughly the top 20% price
    # calculating residuals - LightGBM
    residuals_lgb = y - pred_lgb
    threshold_lgb = -0.8 * residuals_lgb.std()
    abnormal_low_lgb = residuals_lgb < threshold_lgb

    # calculating residuals - RandomForestRegressor
    residuals_rf = y - pred_rf
    threshold_rf = -0.8 * residuals_rf.std()
    abnormal_low_rf = residuals_rf < threshold_rf

    # calculating residuals - CatBoostRegressor
    residuals_cb = y - pred_cb
    threshold_cb = -0.5 * residuals_cb.std()
    abnormal_low_cb = residuals_cb < threshold_cb

    # Assign the boolean flag column to the dataframe
    df_raw['abnormal_low_lgb'] = abnormal_low_lgb
    df_raw['abnormal_low_rf'] = abnormal_low_rf
    df_raw['abnormal_low_cb'] = abnormal_low_cb

    # Filter rows flagged as abnormal low price  (use & not and)
    filtered_df = df_raw[df_raw['abnormal_low_lgb'] & df_raw['abnormal_low_rf'] & df_raw['abnormal_low_cb']]
       # df_all_model = pd.concat([df_all_model, filtered_df], ignore_index=False)

    filtered_df.to_csv('cheapCar/cheapCarList_deptid.csv', mode='w', header=True, index=True)
    print(f"Found {len(filtered_df)} abnormally low-priced cars.")
    # Return or further process these entries as needed
    #X = df.drop(['price', 'subject', 'url', 'u_car_version'], axis=1)

def clean_process_and_shuffle_data():
    df_raw = pd.read_csv(csv_path)
    df = df_raw.drop_duplicates()
    threshold = df['price'].quantile(0.995)
    df = df[df['price'] <= threshold]
    df = df.set_index('id')
    #print(df.head(10))
    
    categorical_columns = ['model', 'activity_sector', 'vehicle_type', 'u_car_brand',
                            'vehicule_color', 'critair', 'vehicle_damage', 'u_car_finition',
                            'vehicle_history_report_status', 'spare_parts_availability', 
                            'car_price_positioning']
    # Replace missing values in these columns with a new category label like 'Missing'
    for col in categorical_columns:
        df[col] = df[col].fillna('Missing')
 
    # Now apply pd.get_dummies which will create a separate dummy column for 'Missing'
    df = pd.get_dummies(df, columns=categorical_columns)
    
    # Convert date columns to datetime first, then to numeric timestamps
    df['first_publication_date'] = pd.to_datetime(df['first_publication_date'], format='mixed', dayfirst=True, errors='raise')
    df['regdate'] = pd.to_datetime(df['regdate'], format='%Y')
    df['issuance_date'] = pd.to_datetime(df['issuance_date'], format='%b-%y', errors='coerce')
    df['vehicle_technical_inspection_a'] = pd.to_datetime(df['vehicle_technical_inspection_a'], format='%Y', errors='coerce')

    # Now convert datetime objects to numeric timestamps (seconds since epoch)
    date_cols = ['first_publication_date', 'regdate', 'issuance_date', 'vehicle_technical_inspection_a']
    for col in date_cols:
        df[col] = df[col].astype('int64') // 10**9  

    bool_columns = ['licence_plate_available', 'recent_used_vehicle', 'is_import','has_visibility_option']
    # Convert True/False to 1/0   
    df[bool_columns] = df[bool_columns].astype(float)
    
    #shuffle and store in a new df then .reset_index(drop=True) - resets the index of the resulting DataFrame. drop=True: means it drops the old index instead of adding it as a new column.
    df = df.sample(frac=1, random_state=42)
    #print(df.head(10))
    return df

def train_and_save_models(df):

    y = df['price']
    X = df.drop(['price', 'subject', 'url', 'u_car_version','region_id'], axis=1)

    # Train LightGBM on all data
    train_data = lgb.Dataset(X, label=y)
    params = {
        'objective': 'regression',
        'metric': 'rmse',
        'random_state': 42,
        'verbosity': -1
    }
    lgb_model = lgb.train(params, train_data, num_boost_round=1000)
    lgb_model.save_model("model_saves/lightgbm_model.txt")

    # Train Random Forest on all data
    rf_model = RandomForestRegressor(random_state=42)
    rf_model.fit(X, y)
    joblib.dump(rf_model, "model_saves/random_forest_model.joblib")

    # Train CatBoost on all data
    cb_model = CatBoostRegressor(random_seed=42, verbose=0)
    cb_model.fit(X, y)
    cb_model.save_model("model_saves/catboost_model.cbm")

    print("Models trained and saved.")

if __name__ == "__main__":
    main()

    '''
    train and tested on All models:
    LightGBM RMSE: 1790.61
    Random Forest RMSE: 1916.67
    CatBoost RMSE: 1720.06

    train and tested on Kona:
    LightGBM RMSE: 1215.99
    Random Forest RMSE: 1311.79
    CatBoost RMSE: 1081.23

    train and tested on Duster (with exclusing top 1% prices):
    LightGBM RMSE: 1308.73
    Random Forest RMSE: 1386.83
    CatBoost RMSE: 1239.30

    train on all and testes on Kona:
    LightGBM RMSE: 1178.85
    Random Forest RMSE: 1343.59
    CatBoost RMSE: 987.05

    '''

    '''
    #models = ['Duster', 'Corolla', 'Rav 4', 'Niro', 'Kona', 'Cx-30', 'Cr-v', 'Hr-v', 'Nx', 'Tucson']

    #df = df[(df['price'] < 31000) | (df['model'].str.contains('Duster'))]
    #df = df[df['model'].str.contains('Duster')]
    
    #Local Save of the df
    #df_original_raw = df.copy()
    df_ids = df[['id', 'subject', 'url']].copy()

    '''


    '''
    collumn after processing

    $ python botG.py
    Voulez-vous mettre à jour la base de données ? (o/n) : n
    ['first_publication_date', 'category_id', 'regdate',
    'fuel', 'mileage', 'is_import',
    'gearbox', 'issuance_date', 'horsepower',
    'horse_power_din', 'licence_plate_available', 'recent_used_vehicle',
    'car_price_min', 'car_price_max', 'has_visibility_option',
    'old_price', 'vehicle_technical_inspection_a', 'model_CX-30',
    'model_Corolla', 'model_Cr-v', 'model_Duster',
      'model_Hr-v', 'model_Kona', 'model_NX',
        'model_Niro', 'model_Nx', 'model_Rav 4',
          'model_Tucson', 'activity_sector_1.0', 'activity_sector_5.0',
            'activity_sector_6.0', 'activity_sector_9.0', 'activity_sector_Missing',
              'vehicle_type_4x4', 'vehicle_type_Missing', 'vehicle_type_autre',
                'vehicle_type_berline', 'vehicle_type_break', 'vehicle_type_citadine',
                  'vehicle_type_coupe', 'vehicle_type_monospace', 'vehicle_type_voituresociete',
                    'u_car_brand_DACIA', 'u_car_brand_HONDA', 'u_car_brand_HYUNDAI',
                      'u_car_brand_KIA', 'u_car_brand_LEXUS', 'u_car_brand_MAZDA',
                        'u_car_brand_TOYOTA', 'vehicule_color_Missing', 'vehicule_color_argent',
                          'vehicule_color_autre', 'vehicule_color_beige', 'vehicule_color_blanc',
  'vehicule_color_bleu', 'vehicule_color_bordeaux', 'vehicule_color_golden',
    'vehicule_color_gris', 'vehicule_color_ivoire', 'vehicule_color_jaune',
      'vehicule_color_marron', 'vehicule_color_noir', 'vehicule_color_orange',
        'vehicule_color_rouge', 'vehicule_color_vert', 'vehicule_color_violet',
          'critair_0.0', 'critair_1.0', 'critair_2.0',
            'critair_3.0', 'critair_4.0', 'critair_5.0',
              'critair_6.0', 'critair_Missing', 'vehicle_damage_Missing',
                'vehicle_damage_damaged', 'vehicle_damage_excellent_condition', 'vehicle_damage_good_overall_condition',
                  'vehicle_damage_major_repairs_needed', 'vehicle_damage_minor_repairs_needed', 'vehicle_damage_normal_wear_and_tear',
                    'vehicle_damage_not_drivable', 'vehicle_damage_undamaged', 'u_car_finition_15 ans', 'u_car_finition_20ème Anniversaire',
                      'u_car_finition_Access', 'u_car_finition_Active', 'u_car_finition_Active Business', 'u_car_finition_Advance',
                        'u_car_finition_Advance Plus', 'u_car_finition_Advance Style', 'u_car_finition_Advance Tech', 'u_car_finition_Air',
                          'u_car_finition_Ambiance', 'u_car_finition_Base', 'u_car_finition_Black Collector', 'u_car_finition_Black Edition',
                            'u_car_finition_Black Touch', 'u_car_finition_Business', 'u_car_finition_Business 2017', 'u_car_finition_Business Executive',
                              'u_car_finition_Centre-Line', 'u_car_finition_Club Edition', 'u_car_finition_Collection', 'u_car_finition_Confort',
                                'u_car_finition_Creative', 'u_car_finition_Delsey', 'u_car_finition_Design', 'u_car_finition_Design Business',
  'u_car_finition_Dynamic', 'u_car_finition_Dynamic Business', 'u_car_finition_Dynamic Edition',
    'u_car_finition_Edition 1', 'u_car_finition_Elegance', 'u_car_finition_Essentiel', 'u_car_finition_Exclusive', 
      'u_car_finition_Exclusive Navi', 'u_car_finition_Exclusive-Line', 'u_car_finition_Executive',
        'u_car_finition_Executive Navi', 'u_car_finition_Executive Toit Pano', 'u_car_finition_Expression',
          'u_car_finition_Extreme', 'u_car_finition_Extreme+', 'u_car_finition_F SPORT', 'u_car_finition_F SPORT Executive',
            'u_car_finition_GR Sport', 'u_car_finition_Homura', 'u_car_finition_Initia', 'u_car_finition_Inspiration',
              'u_car_finition_Intuitive', 'u_car_finition_JBL Edition', 'u_car_finition_Journey', 'u_car_finition_Lauréate',
                'u_car_finition_Lauréate Plus', 'u_car_finition_Life', 'u_car_finition_Lounge', 'u_car_finition_Luxe',
                  'u_car_finition_Luxe Plus', 'u_car_finition_Mat Edition', 'u_car_finition_Missing', 'u_car_finition_Motion',
                    'u_car_finition_N Line', 'u_car_finition_N Line Creative', 'u_car_finition_N Line Edition',
                      'u_car_finition_N Line Executive', 'u_car_finition_Nagisa', 'u_car_finition_Pack', 'u_car_finition_Pack Business',
                        'u_car_finition_Premium', 'u_car_finition_Premium Business', 'u_car_finition_Première Edition', 'u_car_finition_Prestige',
  'u_car_finition_Prestige +', 'u_car_finition_SL 10 ans', 'u_car_finition_Silver Edition', 'u_car_finition_Silver Line',
    'u_car_finition_Sport Edition', 'u_car_finition_Sportline', 'u_car_finition_Steel', 'u_car_finition_Style',
      'u_car_finition_Techroad', 'u_car_finition_Tendance', 'u_car_finition_Trail', 'u_car_finition_Turbo Sport',
        'u_car_finition_e-Active Business', 'vehicle_history_report_status_Missing', 'vehicle_history_report_status_broken',
          'vehicle_history_report_status_hidden', 'vehicle_history_report_status_visible', 'spare_parts_availability_1',
            'spare_parts_availability_10', 'spare_parts_availability_11', 'spare_parts_availability_12', 'spare_parts_availability_13',
              'spare_parts_availability_15', 'spare_parts_availability_18', 'spare_parts_availability_19', 'spare_parts_availability_2',
                'spare_parts_availability_20', 'spare_parts_availability_25', 'spare_parts_availability_3', 'spare_parts_availability_30',
                  'spare_parts_availability_4', 'spare_parts_availability_5', 'spare_parts_availability_6', 'spare_parts_availability_7',
                    'spare_parts_availability_8', 'spare_parts_availability_9', 'spare_parts_availability_Missing',
                      'spare_parts_availability_non_disponible', 'spare_parts_availability_non_renseignee',
                        'car_price_positioning_Missing', 'car_price_positioning_badge_key_0_5',
                          'car_price_positioning_badge_key_1_5', 'car_price_positioning_badge_key_2_5',
                            'car_price_positioning_badge_key_3_5', 'car_price_positioning_badge_key_4_5',
                              'car_price_positioning_badge_key_5_5', 'car_price_positioning_badge_key_6_5']

    
    '''