# Faktury Analyzer – JDG VAT & PIT Parser

📦 Aplikacja Streamlit do analizy faktur (zakupowych i sprzedażowych) dla jednoosobowej działalności gospodarczej (JDG) – rozliczającej się na zasadach ogólnych, VAT czynny.

## ✅ Funkcjonalności:
- Rozpoznawanie danych z faktur PDF / JPG / PNG
- Ekstrakcja: NIP, produkty, daty, kwoty netto/brutto/VAT, nr konta
- Podział na zakupy i sprzedaż
- Automatyczne obliczenia:
  - VAT do zapłaty
  - PIT wg progów 12%/32%
- Uwzględnianie nadpłat / niedopłat VAT i PIT w kolejnych miesiącach

## 🚀 Jak uruchomić lokalnie?

```bash
pip install -r requirements.txt
streamlit run faktury_app.py
```

## 🌐 Hosting na Streamlit Cloud
Ten projekt jest gotowy do wdrożenia na [https://streamlit.io/cloud](https://streamlit.io/cloud) – wystarczy podpiąć to repozytorium GitHub.