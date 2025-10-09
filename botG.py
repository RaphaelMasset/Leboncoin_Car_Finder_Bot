from datetime import datetime
import lbc, csv, utils
import pandas as pd
import time
import random
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import root_mean_squared_error

today_date = datetime.now().strftime("%Y_%m_%d")

ALL = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&price=1000-max&u_car_brand=HONDA,TOYOTA,LEXUS,MAZDA,KIA,DACIA,HYUNDAI&fuel=1,6,8&u_car_model=HONDA_CR-V,HONDA_HR-V,TOYOTA_Corolla,MAZDA_CX-30,LEXUS_NX,TOYOTA_RAV4,KIA_Niro,DACIA_Duster,HYUNDAI_Kona,HYUNDAI_Tucson&sort=time&order=desc"

csv_path='searchData/output_ALL.csv'

def main():
    search_result_dict = search_and_return_dict(ALL)  
    
    df = pd.DataFrame(search_result_dict)
    
    utils.append_new_ads_to_csv(df, csv_path=csv_path, key='id')

    #learning()
    #utils.clean_collumns(csv_path)
    #print(df.head(5))
    #non_missing_counts = df.count()
    #print(non_missing_counts)

    #dataset = updatedCsv(searchResult)
    #learnAndPrint(dataset)

def search_and_return_dict(URL):
    add_dict = {} 
    for key in utils.AD_FIELDS + utils.AD_FIELD_ATTRIBUTE_KEYS + utils.AD_FIELDS_2:
        add_dict[key] = []

    page=1
    #print(add_dict.keys())

    #loop through pages
    while True:
        try:
            searchResultObject = utils.search_page_with_link(URL, resultLimit=100, pageNumber=page)   
            #trying to lure data dome protection
            time.sleep(random.uniform(1, 4))
                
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
                        add_dict[key].append(val)     
            page+=1
            #page=random.uniform(1, 100)
            
        except Exception as e:
            #still return surrecnt ditionary if error e.g. blocked by datadome
            print(f"Error on page {page}: {e}")
            return add_dict
    return add_dict

def learning():

    df = pd.read_csv(csv_path)
    df_original_raw = df.copy()
    categorical_columns = ['model', 'activity_sector', 'vehicle_type', 'car_contract', 'u_car_brand',
                       'vehicule_color', 'critair', 'vehicle_damage', 'u_car_finition',
                       'vehicle_history_report_status', 'spare_parts_availability', 
                       'vehicle_euro_emissions_standard', 'car_price_positioning']
    # Replace missing values in these columns with a new category label like 'Missing'
    for col in categorical_columns:
        df[col] = df[col].fillna('Missing')

     # Now apply pd.get_dummies which will create a separate dummy column for 'Missing'
    df = pd.get_dummies(df, columns=categorical_columns)
    
    # Convert date columns to datetime first, then to numeric timestamps
    df['first_publication_date'] = pd.to_datetime(df['first_publication_date'], dayfirst=True)
    df['regdate'] = pd.to_datetime(df['regdate'], format='%Y')
    df['issuance_date'] = pd.to_datetime(df['issuance_date'], format='%b-%y', errors='coerce')
    df['vehicle_battery_state_of_health_date'] = pd.to_datetime(df['vehicle_battery_state_of_health_date'], format='%b-%y', errors='coerce')
    df['vehicle_technical_inspection_a'] = pd.to_datetime(df['vehicle_technical_inspection_a'], format='%Y', errors='coerce')

    # Now convert datetime objects to numeric timestamps (seconds since epoch)
    date_cols = ['first_publication_date', 'regdate', 'issuance_date', 'vehicle_battery_state_of_health_date', 'vehicle_technical_inspection_a']
    for col in date_cols:
        df[col] = df[col].astype('int64') // 10**9  

    bool_columns = ['licence_plate_available', 'recent_used_vehicle', 'is_import','has_visibility_option']
    # Convert True/False to 1/0   
    df[bool_columns] = df[bool_columns].astype(float)
    
    #.reset_index(drop=True) -  resets the index of the resulting DataFrame. drop=True: means it drops the old index instead of adding it as a new column.
    df_shuffled = df.sample(frac=1, random_state=42).reset_index(drop=True)
    df_original_shuffled = df_original_raw.sample(frac=1, random_state=42).reset_index(drop=True)
    y = df_shuffled['price']
    #axis=0 means operate across rows #axis=1 means operate across columns 
    df_shuffled = df_shuffled.drop(['price', 'subject', 'url','id','u_car_version'], axis=1)  # exclude non-numeric, non-predictive columns and target variable
    #df.to_csv('searchData/output_ALL_normalized.csv', index=False)
    X = df_shuffled

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    train_data = lgb.Dataset(X_train, label=y_train)
    valid_data = lgb.Dataset(X_test, label=y_test, reference=train_data)
    params = {
        'objective': 'regression',
        'metric': 'rmse',
        'random_state': 42
    }

    model = lgb.train(
        params,
        train_data,
        num_boost_round=1000,
        valid_sets=[train_data, valid_data]
    )
                
    # Method 1: Cars cheap relative to their characteristics
    y_pred_all = model.predict(X, num_iteration=model.best_iteration)
    residuals = y - y_pred_all  # actual - predicted

    # Find cars where actual price is 1.5 std deviations below predicted
    threshold = -2 * residuals.std()  
    abnormal_low_indices = residuals < threshold

    # Filter out cars over 20k euros
    price_filter = y <= 20000
    hybrid_filter = ~((df_original_shuffled['fuel'].isin([6, 8])) & (df_original_shuffled['mileage'] > 50000))

    # Combine all filters
    combined_filter = abnormal_low_indices & price_filter & hybrid_filter

    # Get underpriced cars under 20k
    underpriced_cars = df_original_shuffled[combined_filter][['subject', 'url', 'model', 'price', 'mileage', 'regdate', 'u_car_brand', 'fuel']].copy()
    underpriced_cars['predicted_price'] = y_pred_all[combined_filter]
    underpriced_cars['price_difference'] = residuals[combined_filter]

    # Add fuel type description
    underpriced_cars['fuel_type'] = underpriced_cars['fuel'].map({
        1: 'Gasoline',
        2: 'Diesel', 
        6: 'Hybrid',
        8: 'Hybrid'
    }).fillna('Other')

    print(f"Found {len(underpriced_cars)} underpriced cars under 20k euros (excluding high-mileage hybrids)")
    print(f"Threshold: {threshold:.2f}")

    # Save to CSV
    underpriced_cars.to_csv('underpriced_cars_filtered.csv', index=False)
    print("CSV saved: underpriced_cars_filtered.csv")


if __name__ == "__main__":
    main()