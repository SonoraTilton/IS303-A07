"""
Build A07
Sonora Tilton

Quote Collection Analysis Pipeline

Inputs: quotes.toscrape.com (3 pages)
Processes:
- scrape quote data
- store in SQLite via Peewee
- query and analyze with Pandas
- create chart
Outputs: printed analysis, quotes_per_author.png, quotes.db
"""

import requests
from bs4 import BeautifulSoup
from peewee import SqliteDatabase, Model, CharField
import pandas as pd
import matplotlib.pyplot as plt
import time

db = SqliteDatabase("quotes.db")

class Quotes(Model):
    text = CharField(unique=True)
    author = CharField()
    tags = CharField()
    class Meta:
        database = db

def fetch_and_parse(url):
    response = requests.get(url)
    if response.status_code != 200:
        print(f"Failed: {response.status_code}")
    else:
        return BeautifulSoup(response.text, "html.parser")
    return None


def scrape_quotes():
    for page_num in range(1,4):
        url = f"https://quotes.toscrape.com/page/{page_num}/"
        soup = fetch_and_parse(url)
        if soup:
            for quote_div in soup.find_all("div", class_="quote"):
                text = quote_div.find("span", class_="text").get_text()
                author = quote_div.find("small", class_="author").get_text()
                tags = ", ".join([tag.get_text() for tag in quote_div.find_all("a", class_="tag")])
                quote_data = {"text": text, "author": author, "tags": tags}
                store_quote(quote_data)
        time.sleep(1)

def store_quote(data):
    existing = Quotes.get_or_none(
        (Quotes.text == data["text"]) &
        (Quotes.author == data["author"]) &
        (Quotes.tags == data["tags"])
        )
    if existing:
        print(f"Skipping {data['author']}'s quote about {data['tags']}")
        return
    Quotes.create(**data)

def analyze_quotes():
    df = pd.read_sql("SELECT * FROM Quotes", db.connection())
    quotes_per_author = df.groupby("author")["text"].count()
    print(quotes_per_author)
    print(df["tags"].str.split(", ").explode().value_counts())
    return quotes_per_author

def create_chart(quotes_per_author):
    quotes_per_author.plot(kind="bar", color="purple")
    plt.title("Number of Quotes per Author")
    plt.xlabel("Author")
    plt.ylabel("Number of Quotes")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig("quotes_per_author.png")
    plt.show()
    print("\nChart saved as quotes_per_author.png")


def main():
    db.connect()
    db.create_tables([Quotes])
    scrape_quotes()
    df = analyze_quotes()
    create_chart(df)
    db.close()

main()
