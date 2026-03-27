import requests
import pandas as pd
from sqlalchemy import create_engine, Column, Integer, String, Float, BigInteger
from sqlalchemy.orm import declarative_base, Session
from datetime import datetime

engine = create_engine("mysql+mysqlconnector://root:@localhost/school", echo=False)
Base = declarative_base()


class Crypto(Base):
    __tablename__ = "crypto_prices"

    id             = Column(Integer, primary_key=True, autoincrement=True)
    coin_id        = Column(String(100))
    name           = Column(String(100))
    symbol         = Column(String(20))
    current_price  = Column(Float)
    market_cap     = Column(BigInteger)
    price_change   = Column(Float)  
    fetched_at     = Column(String(50))  

Base.metadata.create_all(engine)
print("Table ready.")


url = "https://api.coingecko.com/api/v3/coins/markets"

params = {
    "vs_currency": "inr",        
    "order": "market_cap_desc",  
    "per_page": 10,             
    "page": 1
}

response = requests.get(url, params=params)
data = response.json()

print(f"API Status: {response.status_code}")  
print(f"Coins fetched: {len(data)}")


df = pd.DataFrame(data)


df = df[["id", "name", "symbol", "current_price", "market_cap", "price_change_percentage_24h"]]
df = df.rename(columns={"price_change_percentage_24h": "price_change"})
df["fetched_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

print("\nProcessed Data:")
print(df)


try:
    with Session(engine) as session:
        for _, row in df.iterrows():
            crypto = Crypto(
                coin_id       = row["id"],
                name          = row["name"],
                symbol        = row["symbol"],
                current_price = row["current_price"],
                market_cap    = row["market_cap"],
                price_change  = row["price_change"],
                fetched_at    = row["fetched_at"]
            )
            session.add(crypto)
        session.commit()
        print("\nData saved to database.")

except Exception as e:
    print(f"Error: {e}")


print("\n--- CRYPTO INSIGHTS ---")
print(f"Most expensive coin : {df.loc[df['current_price'].idxmax(), 'name']} → ₹{df['current_price'].max():,.0f}")
print(f"Biggest 24h gainer  : {df.loc[df['price_change'].idxmax(), 'name']} → {df['price_change'].max():.2f}%")
print(f"Biggest 24h loser   : {df.loc[df['price_change'].idxmin(), 'name']} → {df['price_change'].min():.2f}%")
print(f"Total market cap    : ₹{df['market_cap'].sum():,.0f}")
print("\n--- ADDITIONAL INSIGHTS ---")
print(f"Coins analyzed     : {len(df)}")
print(f"Average price      : ₹{df['current_price'].mean():,.0f}")
print(f"Total volume       : ₹{df['market_cap'].sum():,.0f}")