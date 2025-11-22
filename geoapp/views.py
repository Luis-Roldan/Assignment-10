import random
import requests
from datetime import datetime
from django.shortcuts import render
from .forms import ContinentForm
from pymongo import MongoClient

# MongoDB Connection
MONGO_URI = 'mongodb://172.31.71.24:27017'
client = MongoClient(MONGO_URI)
db = client.geodata

# OpenWeatherMap API Key
OPENWEATHERMAP_API_KEY = '662b03a52b483da323c01b2019b1e2da'

def continent_view(request):
    """Main view to select continent and display weather"""
    if request.method == 'POST':
        form = ContinentForm(request.POST)
        if form.is_valid():
            continent = form.cleaned_data['continent']
            
            # Fetch countries from REST Countries API
            response = requests.get(f"https://restcountries.com/v3.1/region/{continent}")
            countries_data = response.json()
            
            # Filter countries with capitals
            countries_with_capitals = [c for c in countries_data if c.get("capital")]
            
            # Select 5 random countries
            countries = random.sample(countries_with_capitals, min(5, len(countries_with_capitals)))
            
            results = []
            
            # Fetch weather for each capital
            for c in countries:
                capital = c.get("capital", [""])[0]
                name = c.get("name", {}).get("common", "")
                pop = c.get("population", 0)
                
                try:
                    weather = requests.get(
                        f"https://api.openweathermap.org/data/2.5/weather",
                        params={"q": capital, "appid": OPENWEATHERMAP_API_KEY, "units": "metric"}
                    ).json()
                    temp = weather['main']['temp']
                    desc = weather['weather'][0]['description']
                except:
                    temp = None
                    desc = "Not found"
                
                results.append({
                    "country": name,
                    "capital": capital,
                    "population": pop,
                    "temperature_celsius": temp,
                    "weather_description": desc
                })
            
            # Save to MongoDB
            record = {
                "continent": continent,
                "search_timestamp": datetime.utcnow().isoformat(),
                "results": results
            }
            db.searches.insert_one(record)
            
            return render(request, "search_results.html", {"results": results})
    else:
        form = ContinentForm()
    
    return render(request, "continent_form.html", {"form": form})

def history_view(request):
    """View search history from MongoDB"""
    history = list(db.searches.find().sort("search_timestamp", -1))
    return render(request, "history.html", {"history": history})
