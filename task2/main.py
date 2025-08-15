import requests, csv, json, argparse, sys

API_URL = "https://restcountries.com/v3.1/all?fields=name,population,area,region"

def fetch_data():
    try:
        r = requests.get(API_URL, timeout=10)
        r.raise_for_status()
        return r.json()
    except requests.RequestException as e:
        print(f"Error fetching data: {e}")
        sys.exit(1)

def process_data(data):
    countries = []
    for c in data:
        name = c.get("name", {}).get("common", "Unknown")
        pop = c.get("population", 0)
        area = c.get("area", 0)
        region = c.get("region", "Unknown")
        countries.append({"name": name, "population": pop, "area": area, "region": region})
    return countries

def display_summary(countries):
    total_pop = sum(c['population'] for c in countries)
    avg_area = sum(c['area'] for c in countries) / len(countries)
    print(f"Total Countries: {len(countries)}")
    print(f"Total Population: {total_pop:,}")
    print(f"Average Area: {avg_area:,.2f} sq km\n")

def display_top5_by_population(countries):
    top5 = sorted(countries, key=lambda x: x['population'], reverse=True)[:5]
    print("Top 5 Countries by Population:")
    for i, c in enumerate(top5, 1):
        print(f"{i}. {c['name']} - {c['population']:,}")

def save_to_file(countries, fmt):
    if fmt == "csv":
        with open("countries.csv", "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["name", "population", "area", "region"])
            writer.writeheader()
            writer.writerows(countries)
    elif fmt == "json":
        with open("countries.json", "w") as f:
            json.dump(countries, f, indent=2)
    print(f"Data saved to countries.{fmt}")

def main():
    parser = argparse.ArgumentParser(description="Fetch and process country data from REST Countries API")
    parser.add_argument("--save", choices=["csv", "json"], help="Save data to file")
    args = parser.parse_args()

    raw_data = fetch_data()
    countries = process_data(raw_data)
    display_summary(countries)
    display_top5_by_population(countries)

    if args.save:
        save_to_file(countries, args.save)

if __name__ == "__main__":
    main()
