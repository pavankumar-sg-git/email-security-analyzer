"""
One-time script to clean the raw downloaded CSV into datasets/spam.csv
with just two columns: label, message.
"""
import pandas as pd

df = pd.read_csv('datasets/spam_raw.csv', encoding='latin-1')
df = df[['v1', 'v2']]
df.columns = ['label', 'message']
df = df.dropna(subset=['message'])
df['label'] = df['label'].str.strip().str.lower()
df = df[df['label'].isin(['ham', 'spam'])]
df = df.drop_duplicates(subset=['message']).reset_index(drop=True)

df.to_csv('datasets/spam.csv', index=False)
print(f'Saved {len(df)} rows to datasets/spam.csv')
print(df['label'].value_counts())