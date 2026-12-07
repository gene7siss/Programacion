from collections import Counter
import time
import requests

BASE_URL = "https://pokeapi.co/api/v2"
CACHE = {}


def fetch_json(url: str, timeout: int = 15, retries: int = 3) -> dict | None:
    """Realiza una petición GET con caché, reintentos y manejo de errores HTTP/red."""
    if not url:
        return None
    if url in CACHE:
        return CACHE[url]

    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            data = response.json()
            if not isinstance(data, dict):
                return None
            CACHE[url] = data
            return data
        except requests.exceptions.Timeout:
            print(f"[Aviso] Timeout en {url} (intento {attempt}/{retries})")
        except requests.exceptions.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "desconocido"
            print(f"[Error HTTP {status}] en {url}")
            return None
        except requests.exceptions.RequestException as exc:
            print(f"[Error de red] en {url}: {exc} (intento {attempt}/{retries})")

        if attempt < retries:
            time.sleep(0.5 * attempt)

    return None


def paginate_all(endpoint_path: str, limit: int = 100) -> list[dict]:
    """Obtiene todos los resultados de un endpoint paginado de PokeAPI."""
    results = []
    url = f"{BASE_URL}/{endpoint_path.lstrip('/')}?limit={limit}&offset=0"

    while url:
        data = fetch_json(url)
        if not data:
            break
        page_items = data.get("results")
        if isinstance(page_items, list):
            results.extend(page_items)
        next_url = data.get("next")
        url = next_url if isinstance(next_url, str) and next_url.strip() else None

    return results


def get_kanto_species_names() -> set[str]:
    """Obtiene los nombres de especies de la región de Kanto."""
    pokedex = fetch_json(f"{BASE_URL}/pokedex/kanto")
    names = set()
    if pokedex and isinstance(pokedex.get("pokemon_entries"), list):
        for entry in pokedex["pokemon_entries"]:
            species = entry.get("pokemon_species") or {}
            name = species.get("name")
            if isinstance(name, str) and name:
                names.add(name)
    return names


def get_johto_species_names() -> set[str]:
    """Obtiene los nombres de especies de la región de Johto."""
    pokedex = fetch_json(f"{BASE_URL}/pokedex/original-johto")
    names = set()
    if pokedex and isinstance(pokedex.get("pokemon_entries"), list):
        for entry in pokedex["pokemon_entries"]:
            species = entry.get("pokemon_species") or {}
            name = species.get("name")
            if isinstance(name, str) and name:
                names.add(name)
    return names


def get_pokemon_by_type(type_name: str) -> list[str]:
    """Devuelve la lista de nombres de Pokémon asociados a un tipo."""
    data = fetch_json(f"{BASE_URL}/type/{type_name}")
    names = []
    if data and isinstance(data.get("pokemon"), list):
        for item in data["pokemon"]:
            poke = item.get("pokemon") or {}
            name = poke.get("name")
            if isinstance(name, str) and name:
                names.append(name)
    return names


def get_base_stat(pokemon_data: dict, stat_name: str) -> int | None:
    """Extrae el valor de una estadística base específica de un diccionario de Pokémon."""
    stats = pokemon_data.get("stats")
    if not isinstance(stats, list):
        return None
    for entry in stats:
        stat_info = entry.get("stat") or {}
        if stat_info.get("name") == stat_name:
            val = entry.get("base_stat")
            if isinstance(val, (int, float)):
                return int(val)
    return None


# 1a) Pokémon de tipo fuego en Kanto
def pregunta_1a_fuego_kanto() -> tuple[int, list[str]]:
    fire_pokemon = set(get_pokemon_by_type("fire"))
    kanto_species = get_kanto_species_names()
    matches = []

    for poke_name in sorted(fire_pokemon):
        poke_data = fetch_json(f"{BASE_URL}/pokemon/{poke_name}")
        if not poke_data:
            continue
        species = poke_data.get("species") or {}
        species_name = species.get("name")
        if species_name in kanto_species:
            matches.append(poke_name)

    return len(matches), matches


# 1b) Pokémon tipo agua con altura > 10
def pregunta_1b_agua_altura_mayor_10() -> list[tuple[str, int]]:
    water_pokemon = get_pokemon_by_type("water")
    results = []

    for poke_name in water_pokemon:
        poke_data = fetch_json(f"{BASE_URL}/pokemon/{poke_name}")
        if not poke_data:
            continue
        height = poke_data.get("height")
        if isinstance(height, (int, float)) and height > 10:
            results.append((poke_name, int(height)))

    results.sort(key=lambda item: (-item[1], item[0]))
    return results


# 2a) Cadena evolutiva completa de un Pokémon inicial
def traverse_evolution_chain(node: dict, stage: int = 1, path: list[str] | None = None) -> list[str]:
    if path is None:
        path = []
    if not isinstance(node, dict):
        return path

    species = node.get("species") or {}
    species_name = species.get("name", "desconocido")
    details = node.get("evolution_details") or []

    condiciones = []
    if isinstance(details, list):
        for det in details:
            if not isinstance(det, dict):
                continue
            trigger = (det.get("trigger") or {}).get("name")
            min_level = det.get("min_level")
            item = (det.get("item") or {}).get("name")
            partes = []
            if trigger:
                partes.append(f"trigger={trigger}")
            if min_level is not None:
                partes.append(f"nivel>={min_level}")
            if item:
                partes.append(f"item={item}")
            if partes:
                condiciones.append(", ".join(partes))

    cond_str = f" ({' | '.join(condiciones)})" if condiciones else ""
    path.append(f"Etapa {stage}: {species_name}{cond_str}")

    evolves_to = node.get("evolves_to")
    if isinstance(evolves_to, list):
        for child in evolves_to:
            traverse_evolution_chain(child, stage + 1, path)

    return path


def pregunta_2a_cadena_inicial(starter_name: str = "mudkip") -> list[str]:
    species_data = fetch_json(f"{BASE_URL}/pokemon-species/{starter_name.lower()}")
    if not species_data:
        return [f"No se pudo obtener la especie '{starter_name}'."]

    chain_url = (species_data.get("evolution_chain") or {}).get("url")
    chain_data = fetch_json(chain_url)
    if not chain_data or not isinstance(chain_data.get("chain"), dict):
        return [f"No se pudo obtener la cadena evolutiva de '{starter_name}'."]

    return traverse_evolution_chain(chain_data["chain"])


def find_node_in_chain(node: dict, target_species: str) -> dict | None:
    if not isinstance(node, dict):
        return None
    species_name = (node.get("species") or {}).get("name")
    if species_name == target_species:
        return node
    for child in node.get("evolves_to") or []:
        found = find_node_in_chain(child, target_species)
        if found is not None:
            return found
    return None


# 2b) Pokémon de tipo eléctrico sin evoluciones (no evolucionan más)
def pregunta_2b_electrico_sin_evoluciones() -> list[str]:
    electric_pokemon = get_pokemon_by_type("electric")
    no_evo = []

    for poke_name in electric_pokemon:
        poke_data = fetch_json(f"{BASE_URL}/pokemon/{poke_name}")
        if not poke_data:
            continue
        species_name = (poke_data.get("species") or {}).get("name")
        if not species_name:
            continue

        species_data = fetch_json(f"{BASE_URL}/pokemon-species/{species_name}")
        if not species_data:
            continue

        chain_url = (species_data.get("evolution_chain") or {}).get("url")
        chain_data = fetch_json(chain_url)
        if not chain_data or not isinstance(chain_data.get("chain"), dict):
            continue

        node = find_node_in_chain(chain_data["chain"], species_name)
        if node is not None:
            evolves_to = node.get("evolves_to") or []
            if len(evolves_to) == 0:
                no_evo.append(poke_name)

    return sorted(set(no_evo))


# 3a) Mayor ataque base en Johto
def pregunta_3a_mayor_ataque_johto() -> tuple[str, int] | None:
    johto_species = get_johto_species_names()
    all_pokemon = paginate_all("pokemon", limit=100)

    best_poke = None
    best_attack = -1

    for item in all_pokemon:
        poke_name = item.get("name")
        if not poke_name:
            continue
        poke_data = fetch_json(f"{BASE_URL}/pokemon/{poke_name}")
        if not poke_data:
            continue
        species_name = (poke_data.get("species") or {}).get("name")
        if species_name not in johto_species:
            continue

        atk = get_base_stat(poke_data, "attack")
        if atk is not None and atk > best_attack:
            best_attack = atk
            best_poke = poke_name

    if best_poke is None:
        return None
    return best_poke, best_attack


# 3b) Mayor velocidad base que no sea legendario
def pregunta_3b_mayor_velocidad_no_legendario() -> tuple[str, int] | None:
    all_pokemon = paginate_all("pokemon", limit=100)

    best_poke = None
    best_speed = -1

    for item in all_pokemon:
        poke_name = item.get("name")
        if not poke_name:
            continue
        poke_data = fetch_json(f"{BASE_URL}/pokemon/{poke_name}")
        if not poke_data:
            continue

        speed = get_base_stat(poke_data, "speed")
        if speed is None or speed <= best_speed:
            continue

        species_url = (poke_data.get("species") or {}).get("url")
        species_data = fetch_json(species_url)
        if not species_data:
            continue

        is_legendary = bool(species_data.get("is_legendary"))
        is_mythical = bool(species_data.get("is_mythical"))

        if not is_legendary and not is_mythical:
            best_speed = speed
            best_poke = poke_name

    if best_poke is None:
        return None
    return best_poke, best_speed


# 4a) Hábitat más común entre Pokémon de tipo planta
def pregunta_4a_habitat_mas_comun_planta() -> tuple[str, int, dict[str, int]]:
    grass_pokemon = get_pokemon_by_type("grass")
    habitat_counts = Counter()
    seen_species = set()

    for poke_name in grass_pokemon:
        poke_data = fetch_json(f"{BASE_URL}/pokemon/{poke_name}")
        if not poke_data:
            continue
        species_name = (poke_data.get("species") or {}).get("name")
        if not species_name or species_name in seen_species:
            continue
        seen_species.add(species_name)

        species_data = fetch_json(f"{BASE_URL}/pokemon-species/{species_name}")
        if not species_data:
            continue

        habitat_obj = species_data.get("habitat")
        habitat_name = habitat_obj.get("name") if isinstance(habitat_obj, dict) else "sin_habitat"
        habitat_counts[habitat_name or "sin_habitat"] += 1

    most_common = habitat_counts.most_common(1)[0] if habitat_counts else ("ninguno", 0)
    return most_common[0], most_common[1], dict(habitat_counts)


# 4b) Pokémon con menor peso registrado en toda la API
def pregunta_4b_menor_peso_api() -> list[tuple[str, int]]:
    all_pokemon = paginate_all("pokemon", limit=100)
    min_weight = None
    lightest_pokemon = []

    for item in all_pokemon:
        poke_name = item.get("name")
        if not poke_name:
            continue
        poke_data = fetch_json(f"{BASE_URL}/pokemon/{poke_name}")
        if not poke_data:
            continue

        weight = poke_data.get("weight")
        if not isinstance(weight, (int, float)):
            continue

        w = int(weight)
        if min_weight is None or w < min_weight:
            min_weight = w
            lightest_pokemon = [(poke_name, w)]
        elif w == min_weight:
            lightest_pokemon.append((poke_name, w))

    return lightest_pokemon


def main() -> None:
    print("=== 1a) Pokémon de tipo fuego en Kanto ===")
    total_fuego, lista_fuego = pregunta_1a_fuego_kanto()
    print(f"Total: {total_fuego} -> {', '.join(lista_fuego)}\n")

    print("=== 1b) Pokémon tipo agua con altura > 10 ===")
    agua_altos = pregunta_1b_agua_altura_mayor_10()
    print(f"Total encontrados: {len(agua_altos)}")
    for nombre, altura in agua_altos[:15]:
        print(f"  - {nombre}: altura = {altura}")
    if len(agua_altos) > 15:
        print(f"  ... y {len(agua_altos) - 15} más.\n")
    else:
        print()

    print("=== 2a) Cadena evolutiva de inicial (mudkip) ===")
    for linea in pregunta_2a_cadena_inicial("mudkip"):
        print(f"  {linea}")
    print()

    print("=== 2b) Pokémon tipo eléctrico sin evoluciones (sin evolución posterior) ===")
    electricos_sin_evo = pregunta_2b_electrico_sin_evoluciones()
    print(f"Total: {len(electricos_sin_evo)} -> {', '.join(electricos_sin_evo)}\n")

    print("=== 3a) Mayor ataque base en Johto ===")
    top_atk = pregunta_3a_mayor_ataque_johto()
    print(f"Resultado: {top_atk}\n")

    print("=== 3b) Mayor velocidad base no legendario ===")
    top_spd = pregunta_3b_mayor_velocidad_no_legendario()
    print(f"Resultado: {top_spd}\n")

    print("=== 4a) Hábitat más común en tipo planta ===")
    hab_top, hab_count, hab_dist = pregunta_4a_habitat_mas_comun_planta()
    print(f"Más común: {hab_top} ({hab_count}) | Distribución: {hab_dist}\n")

    print("=== 4b) Menor peso registrado en toda la API ===")
    min_peso = pregunta_4b_menor_peso_api()
    print(f"Resultado: {min_peso}")


if __name__ == "__main__":
    main()