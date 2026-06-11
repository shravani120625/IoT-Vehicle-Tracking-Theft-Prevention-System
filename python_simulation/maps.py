def generate_map_link(lat, lon):
    return f"https://maps.google.com/?q={lat},{lon}"


if __name__ == "__main__":
    print(generate_map_link(21.1458, 79.0882))