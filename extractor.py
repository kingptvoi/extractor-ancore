import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# Încarcă cheia API din fișierul .env
load_dotenv()

class AncoreMemorie(BaseModel):
    persoane: list[str] = Field(
        description="Numele proprii sau rolurile persoanelor (ex: Andrei, bunica, profesorul)."
    )
    locatii: list[str] = Field(
        description="Orașe, țări, locuri geografice sau spații specifice (ex: Brașov, cabană, parc)."
    )
    emotii: list[str] = Field(
        description="Emoțiile explicite sau implicite identificate în text (ex: bucurie, teamă, nostalgie)."
    )

def normalizeaza_lista(elemente: list[str]) -> list[str]:
    """Elimină spațiile inutile și duplicatele păstrând ordinea."""
    vazute = set()
    rezultat = []
    for item in elemente:
        curat = item.strip()
        if curat and curat.lower() not in vazute:
            vazute.add(curat.lower())
            rezultat.append(curat)
    return rezultat

def extrage_ancore(text: str) -> dict:
    """Primește un text și returnează dicționarul structurat cu ancore."""
    if not text or not text.strip():
        return {"persoane": [], "locatii": [], "emotii": []}

    client = genai.Client()

    prompt = f"""
    Ești un sistem precis de indexare pentru o bază de date inteligentă.
    Analizează povestea de mai jos și extrage DOAR cuvintele cheie semnificative (ancore de memorie).

    Reguli stricte:
    1. Adu toate cuvintele la forma de bază (nominativ, nearticulat). Exemplu: "cu Andrei" -> "Andrei", "în Munții Bucegi" -> "Munții Bucegi", "eram fericit" -> "fericire".
    2. Nu include pronume (eu, el, noi) la persoane, ci doar nume sau roluri clare (mama, prietenul).
    3. Extrage atât emoțiile scrise direct, cât și pe cele deduse din acțiuni (ex: "plângea în hohote" -> "tristețe").
    4. Dacă o categorie lipsește din text, returnează o listă goală [].

    Text:
    \"\"\"{text}\"\"\"
    """

    raspuns = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AncoreMemorie,
            temperature=0.1,
        ),
    )

    date_brute = json.loads(raspuns.text)

    # Curățăm listele înainte de a le returna
    return {
        "persoane": normalizeaza_lista(date_brute.get("persoane", [])),
        "locatii": normalizeaza_lista(date_brute.get("locatii", [])),
        "emotii": normalizeaza_lista(date_brute.get("emotii", [])),
    }
