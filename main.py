import json
import os
from datetime import datetime
from extractor import extrage_ancore

FISIER_DB = "ancore_db.json"

def incarca_db() -> list[dict]:
    if not os.path.exists(FISIER_DB):
        return []
    with open(FISIER_DB, "r", encoding="utf-8") as f:
        continut = f.read().strip()
    if not continut:
        return []
    return json.loads(continut)

def salveaza_in_db(text: str, ancore: dict):
    db = incarca_db()
    inregistrare = {
        "id": len(db) + 1,
        "data_adaugare": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "text_original": text,
        "ancore": ancore
    }
    db.append(inregistrare)
    with open(FISIER_DB, "w", encoding="utf-8") as f:
        json.dump(db, f, indent=4, ensure_ascii=False)
    print(f"\n[OK] Salvat în {FISIER_DB} cu ID #{inregistrare['id']}.")

def cauta_in_db(cuvant: str):
    """Demonstrează utilitatea 'bazei de date inteligente'."""
    db = incarca_db()
    cuvant = cuvant.lower().strip()
    gasite = []

    for item in db:
        toate_ancorele = (
            item["ancore"]["persoane"]
            + item["ancore"]["locatii"]
            + item["ancore"]["emotii"]
        )
        if any(cuvant in ancora.lower() for ancora in toate_ancorele):
            gasite.append(item)

    if not gasite:
        print(f"Nicio amintire găsită pentru ancora '{cuvant}'.")
        return

    print(f"\nAm găsit {len(gasite)} amintiri legate de '{cuvant}':")
    for g in gasite:
        print(f"- [ID #{g['id']}]: {g['text_original'][:80]}...")
        print(f"  Ancore: {g['ancore']}")

def meniu():
    while True:
        print("\n=== EXTRACTOR DE ANCORE DE MEMORIE ===")
        print("1. Introdu o poveste de la tastatură")
        print("2. Procesează povești dintr-un fișier (povesti.txt)")
        print("3. Caută în baza de date după o ancoră (persoană/locație/emoție)")
        print("4. Ieșire")

        optiune = input("Alege o opțiune (1-4): ").strip()

        if optiune == "1":
            poveste = input("\nScrie povestea:\n> ")
            print("Se analizează textul...")
            ancore = extrage_ancore(poveste)
            print("\nDicționar extras:")
            print(json.dumps(ancore, indent=4, ensure_ascii=False))
            salveaza_in_db(poveste, ancore)

        elif optiune == "2":
            if not os.path.exists("povesti.txt"):
                print("Creează mai întâi fișierul 'povesti.txt' (câte o poveste pe linie).")
                continue
            with open("povesti.txt", "r", encoding="utf-8") as f:
                linii = [linie.strip() for linie in f if linie.strip()]

            for idx, poveste in enumerate(linii, 1):
                print(f"\nProcesez povestea {idx}/{len(linii)}...")
                ancore = extrage_ancore(poveste)
                print(json.dumps(ancore, indent=4, ensure_ascii=False))
                salveaza_in_db(poveste, ancore)

        elif optiune == "3":
            termen = input("Introdu cuvântul cheie căutat (ex: Brașov, bucurie, Maria): ")
            cauta_in_db(termen)

        elif optiune == "4":
            print("La revedere!")
            break
        else:
            print("Opțiune invalidă.")

if __name__ == "__main__":
    meniu()
