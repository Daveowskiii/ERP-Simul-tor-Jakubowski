import json
from abc import ABC, abstractmethod
from datetime import datetime

# --- ČÁST 1: Definice položky ---
class Polozka:
    def __init__(self, nazev, cena, datum, pocet):
        self.nazev = nazev
        self.cena = cena
        self.datum = datetime.strptime(datum, "%Y-%m-%d")
        self.pocet = pocet

    def __repr__(self):
        return f"{self.nazev} (Cena: {self.cena} Kč, Datum: {self.datum.date()}, Ks: {self.pocet})"

# --- ČÁST 2: Návrhový vzor STRATEGY ---
class StrategieOcenovani(ABC):
    @abstractmethod
    def vypocitat_cenu(self, dostupne_polozky, mnozstvi_k_odebrani):
        pass

class StrategieFIFO(StrategieOcenovani):
    def vypocitat_cenu(self, dostupne_polozky, mnozstvi_k_odebrani):
        # Seřadíme od nejstaršího
        serazene_polozky = sorted(dostupne_polozky, key=lambda x: x.datum)
        celkova_cena = 0
        zbyva_odebrat = mnozstvi_k_odebrani
        
        print(f"--- Počítám cenu metodou FIFO (od nejstarších) ---")
        for polozka in serazene_polozky:
            if zbyva_odebrat <= 0: break
            bereme = min(polozka.pocet, zbyva_odebrat)
            celkova_cena += bereme * polozka.cena
            zbyva_odebrat -= bereme
            print(f"  Beru {bereme} ks z várky {polozka.datum.date()} (cena {polozka.cena} Kč/ks)")
        return celkova_cena

class StrategieLIFO(StrategieOcenovani):
    def vypocitat_cenu(self, dostupne_polozky, mnozstvi_k_odebrani):
        # Seřadíme od nejnovějšího (reverse=True)
        serazene_polozky = sorted(dostupne_polozky, key=lambda x: x.datum, reverse=True)
        celkova_cena = 0
        zbyva_odebrat = mnozstvi_k_odebrani

        print(f"--- Počítám cenu metodou LIFO (od nejnovějších) ---")
        for polozka in serazene_polozky:
            if zbyva_odebrat <= 0: break
            bereme = min(polozka.pocet, zbyva_odebrat)
            celkova_cena += bereme * polozka.cena
            zbyva_odebrat -= bereme
            print(f"  Beru {bereme} ks z várky {polozka.datum.date()} (cena {polozka.cena} Kč/ks)")
        return celkova_cena

# --- ČÁST 3: Sklad a Objednávka ---
class Sklad:
    def __init__(self, soubor_json):
        self.zasoby = []
        self.nacti_ze_souboru(soubor_json)

    def nacti_ze_souboru(self, soubor):
        try:
            with open(soubor, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for zaznam in data:
                    nova_polozka = Polozka(
                        zaznam['nazev'], zaznam['cena_za_kus'], 
                        zaznam['datum_naskladneni'], zaznam['pocet_kusu']
                    )
                    self.zasoby.append(nova_polozka)
            print("Data ze skladu úspěšně načtena.")
        except FileNotFoundError:
            print("Chyba: Soubor nenalezen.")

    def najdi_polozky_podle_nazvu(self, nazev):
        return [p for p in self.zasoby if p.nazev == nazev]

class Objednavka:
    def __init__(self, sklad):
        self.sklad = sklad

    def vytvorit_objednavku(self, nazev_zbozi, mnozstvi, strategie: StrategieOcenovani):
        dostupne_polozky = self.sklad.najdi_polozky_podle_nazvu(nazev_zbozi)
        celkem_na_sklade = sum(p.pocet for p in dostupne_polozky)
        
        if celkem_na_sklade < mnozstvi:
            print(f"Chyba: Máme jen {celkem_na_sklade} ks, chtěli jste {mnozstvi}.")
            return

        vysledna_cena = strategie.vypocitat_cenu(dostupne_polozky, mnozstvi)
        print(f"VÝSLEDEK: Cena za {mnozstvi} ks '{nazev_zbozi}' je: {vysledna_cena} Kč.")
        print("-" * 40)

# --- SPUSŤENÍ ---
if __name__ == "__main__":
    muj_sklad = Sklad("sklad.json")
    objednavka = Objednavka(muj_sklad)

    print("\n--- Test 1: Strategie FIFO ---")
    objednavka.vytvorit_objednavku("Pomeranč", 60, StrategieFIFO())

    print("\n--- Test 2: Strategie LIFO ---")
    objednavka.vytvorit_objednavku("Pomeranč", 60, StrategieLIFO())