import antigravity
import datetime
import requests
from bs4 import BeautifulSoup
import pyttsx3

def get_dow_jones():
    # Yahoo Finance URL for Dow Jones Industrial Average
    url = "https://finance.yahoo.com/quote/%5EDJI"
    # Using a standard browser User-Agent to prevent 403 Forbidden errors
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() 
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Yahoo Finance stores real-time market data in <fin-streamer> tags
        price_tag = soup.find("fin-streamer", {"data-symbol": "^DJI", "data-field": "regularMarketPrice"})
        
        if not price_tag:
            raise ValueError("Could not find the targeted price element on the page.")
            
        # Extract the text and remove commas
        price_str = price_tag.text.replace(",", "")
        return price_str

    except requests.exceptions.RequestException as e:
        print(f"Network error while scraping Dow Jones value: {e}")
    except ValueError as e:
        print(f"HTML parsing error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
        
    # Return a fallback value if the web scrape fails
    print("Falling back to simulated value: 39000.00")
    return "39000.00"

def speak_and_print(engine, text):
    print(f"J.A.R.V.I.S.: {text}")
    engine.say(text)
    engine.runAndWait()

def initiate_adventure_protocol():
    engine = pyttsx3.init()
    
    speak_and_print(engine, "Initiating the Adventure Protocol.")
    
    latitude = 18.5204
    longitude = 73.8567

    speak_and_print(engine, "Accessing the global market database.")
    # Get Dow Jones value with error handling
    dow_value = get_dow_jones()
    
    # Get today's date
    today = datetime.date.today().strftime("%Y-%m-%d")
    
    speak_and_print(engine, "Calculating cryptographic coordinates.")
    # Format and encode it into a byte string
    datedow = f"{today}-{dow_value}".encode("utf-8")
    
    print(f"Running geohash with datedow: {datedow}")
    
    # Pass arguments into the geohash function
    try:
        antigravity.geohash(latitude, longitude, datedow)
        speak_and_print(engine, "Coordinates are locked. Good luck.")
    except Exception as e:
        print(f"Error executing antigravity.geohash: {e}")

if __name__ == "__main__":
    initiate_adventure_protocol()
