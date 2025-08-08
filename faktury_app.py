import streamlit as st
import pandas as pd
import pytesseract
from PIL import Image
import fitz  # PyMuPDF
import re
import io

st.set_page_config(layout="wide")
st.title("🧾 Analizator faktur dla JDG – VAT i PIT")

# Inicjalizacja sesji
if "invoices" not in st.session_state:
    st.session_state.invoices = []
if "vat_paid" not in st.session_state:
    st.session_state.vat_paid = {}
if "pit_paid" not in st.session_state:
    st.session_state.pit_paid = {}

# Funkcja do ekstrakcji tekstu z pliku
@st.cache_data
def extract_text_from_file(uploaded_file):
    if uploaded_file.type == "application/pdf":
        doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
        text = "\n".join(page.get_text() for page in doc)
    else:
        image = Image.open(uploaded_file).convert("L")
        text = pytesseract.image_to_string(image, lang="pol")
    return text

# Prosty parser danych faktury
@st.cache_data
def parse_invoice(text):
    # Wzorce regex (uproszczone)
    nip = re.findall(r"NIP[\s:]*([0-9]{10})", text)
    kwoty = re.findall(r"([0-9]+,[0-9]{2})\s+zł", text)
    daty = re.findall(r"\d{2}\.\d{2}\.\d{4}", text)
    konta = re.findall(r"\b\d{26}\b", text)
    produkty = re.findall(r"(?i)(?:towar|usługa|produkt).*", text)

    return {
        "NIP": nip[0] if nip else "",
        "Kwoty": kwoty,
        "Daty": daty,
        "Konto bankowe": konta[0] if konta else "",
        "Produkty": produkty[:5]
    }

# Wczytywanie faktur
uploaded_files = st.file_uploader("Dodaj faktury zakupowe i sprzedażowe", accept_multiple_files=True, type=["png", "jpg", "jpeg", "pdf"])

if uploaded_files:
    for file in uploaded_files:
        text = extract_text_from_file(file)
        data = parse_invoice(text)
        st.session_state.invoices.append({"nazwa": file.name, "dane": data})

# Podział na zakupy i sprzedaż (manualnie tymczasowo)
zakupy = []
sprzedaz = []

st.subheader("📊 Zaklasyfikuj faktury")
for i, f in enumerate(st.session_state.invoices):
    kol1, kol2 = st.columns([3, 1])
    with kol1:
        st.text(f"{f['nazwa']} - {f['dane']['NIP']}")
    with kol2:
        typ = st.radio(f"Rodzaj {i+1}", ["Zakup", "Sprzedaż"], horizontal=True, key=f"typ_{i}")
        if typ == "Zakup":
            zakupy.append(f)
        else:
            sprzedaz.append(f)

# Prosty kalkulator VAT i PIT
vat_zakup = sum(float(x.replace(",", ".")) * 0.23 for f in zakupy for x in f["dane"]["Kwoty"])
vat_sprzedaz = sum(float(x.replace(",", ".")) * 0.23 for f in sprzedaz for x in f["dane"]["Kwoty"])

przychod = sum(float(x.replace(",", ".")) for f in sprzedaz for x in f["dane"]["Kwoty"])
koszt = sum(float(x.replace(",", ".")) for f in zakupy for x in f["dane"]["Kwoty"])
podstawa_pit = przychod - koszt
pit = podstawa_pit * 0.12 if podstawa_pit <= 120000 else 12000 + (podstawa_pit - 120000) * 0.32

st.subheader("📑 Podsumowanie miesiąca")
col1, col2 = st.columns(2)
with col1:
    st.metric("VAT do zapłaty", f"{vat_sprzedaz - vat_zakup:.2f} zł")
    vat_m = st.number_input("VAT zapłacony (jeśli znany)", value=0.0, step=0.01, key="vat_input")
    st.session_state.vat_paid["miesiac"] = vat_m
with col2:
    st.metric("PIT do zapłaty", f"{pit:.2f} zł")
    pit_m = st.number_input("PIT zapłacony (jeśli znany)", value=0.0, step=0.01, key="pit_input")
    st.session_state.pit_paid["miesiac"] = pit_m

# Nadpłaty / niedopłaty
st.subheader("📌 Rozliczenia do przeniesienia na kolejny miesiąc")
v_diff = vat_sprzedaz - vat_zakup - st.session_state.vat_paid.get("miesiac", 0.0)
p_diff = pit - st.session_state.pit_paid.get("miesiac", 0.0)

col3, col4 = st.columns(2)
with col3:
    st.metric("Nadwyżka VAT", f"{v_diff:+.2f} zł")
with col4:
    st.metric("Nadwyżka PIT", f"{p_diff:+.2f} zł")