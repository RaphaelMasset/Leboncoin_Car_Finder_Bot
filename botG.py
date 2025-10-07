import lbc
import csv

def main():
    client = lbc.Client()
    #LIENS
    DUSTER_2019 = "https://www.leboncoin.fr/recherche?category=2&regdate=2019-max&u_car_brand=DACIA&u_car_model=DACIA_Duster"
    JAP_HYBRIDE_2012 = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&u_car_brand=HONDA,TOYOTA,LEXUS,MAZDA,HYUNDAI&u_car_model=HONDA_CR-V,HONDA_HR-V,TOYOTA_Corolla,MAZDA_CX-30,LEXUS_NX,TOYOTA_RAV4,HYUNDAI_Kona,HYUNDAI_Tucson&fuel=8,6&sort=price&order=asc"
    #JAP_HYBRIDE_2012_TOYOTALESS = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&u_car_brand=HONDA,LEXUS,MAZDA,HYUNDAI&u_car_model=HONDA_CR-V,HONDA_HR-V,MAZDA_CX-30,LEXUS_NX,HYUNDAI_Kona,HYUNDAI_Tucson&fuel=8,6&sort=price&order=asc"
    JAP_ESSENCE_2012 = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&u_car_brand=HONDA,TOYOTA,LEXUS,MAZDA,HYUNDAI&fuel=1&u_car_model=HONDA_CR-V,HONDA_HR-V,TOYOTA_Corolla,MAZDA_CX-30,LEXUS_NX,TOYOTA_RAV4,HYUNDAI_Kona,HYUNDAI_Tucson&sort=price&order=asc"
    CRV2012 = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&u_car_brand=HONDA&fuel=1,2&u_car_model=HONDA_CR-V&sort=price&order=asc"
    HRV3 = "https://www.leboncoin.fr/recherche?category=2&regdate=2021-max&u_car_brand=HONDA&u_car_model=HONDA_HR-V&fuel=6"
    HRV2 = "https://www.leboncoin.fr/recherche?category=2&regdate=2010-2025&u_car_brand=HONDA&u_car_model=HONDA_HR-V&fuel=1,2"
    ALL_DusterLess = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&u_car_brand=HONDA,TOYOTA,LEXUS,MAZDA,KIA,HYUNDAI&fuel=1,6,8&u_car_model=HONDA_CR-V,HONDA_HR-V,TOYOTA_Corolla,MAZDA_CX-30,LEXUS_NX,TOYOTA_RAV4,KIA_Niro,HYUNDAI_Kona,HYUNDAI_Tucson&sort=price&order=asc"
    ALL = "https://www.leboncoin.fr/recherche?category=2&regdate=2012-max&u_car_brand=HONDA,TOYOTA,LEXUS,MAZDA,KIA,DACIA,HYUNDAI&fuel=1,6,8&u_car_model=HONDA_CR-V,HONDA_HR-V,TOYOTA_Corolla,MAZDA_CX-30,LEXUS_NX,TOYOTA_RAV4,KIA_Niro,DACIA_Duster,HYUNDAI_Kona,HYUNDAI_Tucson&sort=price&order=asc"
   
    #Learn on a big database 
    # filter later :
    # HRV1-2 filter CVT
    # Duster -inejcito directe
    # Duster courroie distrib
    # Hybrid filter +50kkm

    resultWLink = client.search(
        url=ALL,
        limit=100
    )
    searchResult = lbc.Search()
    dataset = updatedCsv(searchResult)
    learnAndPrint(dataset)

def search():