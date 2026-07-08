# ================================================
# 🚀 ADVANCED PHONE NUMBER OSINT TOOL (Fixed Version)
# Optimized for VS Code
# ================================================

import phonenumbers
from phonenumbers import carrier, geocoder, timezone
from phonenumbers import number_type as phonenumber_type
from opencage.geocoder import OpenCageGeocode
from geopy.geocoders import Nominatim
import folium
import pandas as pd
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint
from dotenv import load_dotenv
import os
import webbrowser
from datetime import datetime

console = Console()
load_dotenv()

class PhoneOSINT:
    def __init__(self):
        self.opencage_key = os.getenv("OPENCAGE_API_KEY")
        self.results = {}

    def get_number_type(self, num):
        try:
            num_type = phonenumber_type.number_type(num)
            types = {
                0: "Unknown", 1: "Fixed Line", 2: "Mobile", 3: "Fixed Line + Mobile",
                4: "Toll-Free", 5: "Premium Rate", 6: "Shared Cost",
                7: "VoIP", 8: "Personal Number", 9: "Pager"
            }
            return types.get(num_type, "Unknown")
        except:
            return "Unknown"

    def analyze(self, phone_number: str):
        try:
            number = phonenumbers.parse(phone_number, None)
            
            self.results = {
                "number": phone_number,
                "valid": phonenumbers.is_valid_number(number),
                "possible": phonenumbers.is_possible_number(number),
                "country_code": number.country_code,
                "national_number": number.national_number,
                "number_type": self.get_number_type(number),
                "location": geocoder.description_for_number(number, "en"),
                "carrier": carrier.name_for_number(number, "en") or "N/A",
                "timezone": ", ".join(timezone.time_zones_for_number(number)) or "N/A",
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }

            self.show_report()
            self.get_coordinates()

        except Exception as e:
            console.print(f"[bold red]❌ Error:[/] {str(e)}")

    def show_report(self):
        table = Table(title="📞 PHONE NUMBER OSINT REPORT", style="cyan")
        table.add_column("Field", style="bold")
        table.add_column("Details", style="green")

        for key, value in self.results.items():
            if key not in ["timestamp"]:
                field_name = key.replace("_", " ").title()
                table.add_row(field_name, str(value))

        console.print(table)

    def get_coordinates(self):
        console.print("\n[bold yellow]🛰️ Fetching GPS Coordinates...[/]")
        
        lat = lng = None
        location_name = self.results.get("location", "")

        # Try OpenCage
        if self.opencage_key:
            try:
                gc = OpenCageGeocode(self.opencage_key)
                results = gc.geocode(location_name)
                if results:
                    lat = results[0]['geometry']['lat']
                    lng = results[0]['geometry']['lng']
            except:
                pass

        # Fallback to Nominatim
        if not lat and location_name:
            try:
                geolocator = Nominatim(user_agent="advanced_phone_osint")
                loc = geolocator.geocode(location_name, timeout=5)
                if loc:
                    lat = loc.latitude
                    lng = loc.longitude
            except:
                pass

        if lat and lng:
            self.results["latitude"] = round(lat, 6)
            self.results["longitude"] = round(lng, 6)
            console.print(f"[bold green]✅ GPS Found:[/] {lat:.6f}, {lng:.6f}")
            self.create_map(lat, lng)
        else:
            console.print("[yellow]⚠️ Could not fetch GPS location[/]")

    def create_map(self, lat, lng):
        m = folium.Map(location=[lat, lng], zoom_start=12)
        folium.Marker(
            [lat, lng],
            popup=f"<b>{self.results['number']}</b><br>{self.results.get('location','')}",
            icon=folium.Icon(color="red", icon="info-sign")
        ).add_to(m)

        filename = f"map_{self.results['national_number']}.html"
        m.save(filename)
        console.print(f"[bold green]✅ Interactive Map Saved:[/] {filename}")
        webbrowser.open(filename)

    def save_to_csv(self):
        if self.results:
            df = pd.DataFrame([self.results])
            filename = f"phone_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            df.to_csv(filename, index=False, encoding='utf-8')
            console.print(f"[bold green]💾 Report Saved:[/] {filename}")


# ====================== MAIN ======================
if __name__ == "__main__":
    console.print(Panel.fit("[bold magenta]🚀 Advanced Phone Number OSINT Tool[/]", border_style="bold"))
    
    tool = PhoneOSINT()
    
    while True:
        phone = console.input("\n[bold cyan]Enter Phone Number (with +Country Code): [/]").strip()
        
        if phone.lower() in ['exit', 'quit', 'q']:
            break
        if phone:
            tool.analyze(phone)
            tool.save_to_csv()
        
        again = console.input("\n[bold]Analyze another number? (y/n): [/]").lower()
        if again != 'y':
            break

    console.print("[bold green]Thank you for using the tool![/]")