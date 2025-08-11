import pandas as pd
import numpy as np

ios = pd.read_csv("AppleStore.csv", encoding="utf8")
android = pd.read_csv("googleplaystore.csv", encoding="utf8")

android = android.drop(index=10472)

duplicate_names = android.loc[android.duplicated(subset='App'), 'App'].unique()
print(f"Number of duplicate apps: {len(duplicate_names)}")
print(f"Example duplicates: {duplicate_names[:15]}")

android['Reviews'] = pd.to_numeric(android['Reviews'], errors='coerce')

android_clean = (android.sort_values('Reviews', ascending=False)
                        .drop_duplicates(subset='App', keep='first')
                        .copy()) 

android_clean['Price'] = (android_clean['Price']
                          .astype(str)
                          .str.replace('$', '', regex=False)
                          .astype(float))

def is_english(series):
    return series.astype(str).apply(lambda name: sum(ord(c) > 127 for c in name) <= 3)

android_clean = android_clean[is_english(android_clean['App'])].copy()
ios = ios[is_english(ios['track_name'])].copy()

android_free = android_clean[android_clean['Price'] == 0.0].copy()
ios_free = ios[ios['price'] == 0.0].copy()

android_free.loc[:, 'Installs'] = (android_free['Installs']
                                   .str.replace(',', '', regex=False)
                                   .str.replace('+', '', regex=False)
                                   .pipe(pd.to_numeric, errors='coerce'))

def freq_table(df, column):
    return df[column].value_counts(normalize=True) * 100

def display_table(df, column):
    table = freq_table(df, column).sort_values(ascending=False)
    for idx, val in table.items():
        print(f"{idx} : {val:.2f}%")

display_table(ios_free, 'prime_genre')

ios_avg_ratings = ios_free.groupby('prime_genre')['rating_count_tot'].mean()
for genre, avg in ios_avg_ratings.items():
    print(f"{genre} : {avg}")

android_avg_installs = android_free.groupby('Category')['Installs'].mean()
for category, avg in android_avg_installs.items():
    print(f"{category} : {avg}")
