import pandas as pd
#  FILTERING MOBILE DATA 
df = pd.read_csv('mobile_data.csv')
df['Brand Name'] = df['Product name'].str.split().str[0]


# extract the ram and rom from the column description 
df['RAM'] = df['Description'].str.extract(r'(\d+\s?GB)\s+RAM')
df['ROM'] = df['Description'].str.extract(r'(\d+\s?GB)\s+(ROM|Storage)')[0]
df_cleaned = df.dropna(subset=['RAM', 'ROM'])
df_cleaned.to_csv('mobile_data.csv', index=False)

df_cleaned.to_csv('mobile_data.csv', index=False)


# FILTERING LAPTOPS DATA 

df1=pd.read_csv('laptop_data.csv')
df1['Brand Name'] = df1['Product name'].str.split().str[0]
def extract_ram(desc):
    try:
        for part in desc.split('|'):
            if "RAM" in part:
                return part.strip()
    except:
        return None
    
def extract_rom(desc):
    try:
        ram_found = False
        for part in desc.split('|'):
            if "RAM" in part:
                ram_found = True
            elif ram_found and ("SSD" in part or "HDD" in part):
                return part.strip()
        return None
    except:
        return None

df1['RAM'] = df1['Description'].apply(extract_ram)
df1['Storage'] = df1['Description'].apply(extract_rom)


df1_cleaned = df1.dropna(subset=['RAM', 'Storage'])
df1_cleaned.to_csv('laptop_data.csv', index=False)


#  FILTERING REFRIGERATORS DATA
df2=pd.read_csv('refrigerator_data.csv')
df2['Brand Name'] = df2['Product name'].str.split().str[0]
df2['Compressor Type'] = df2['Description'].str.split('|').str[0].str.strip()
df2['Stabilizer Type'] = df2['Description'].str.split('|').str[1].str.strip()

df2.to_csv("refrigerator_data.csv", index=False)





