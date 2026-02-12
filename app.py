import streamlit as st
from streamlit_calendar import calendar
from datetime import datetime
import sqlite3

st.set_page_config(page_title="Kalendar Instrukcija", layout="wide")

# --- DATABASE FUNKCIJE ---
def init_db():
    conn = sqlite3.connect('instrukcije.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS termini 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, profesor TEXT, naslov TEXT, start TEXT, end TEXT, boja TEXT)''')
    conn.commit()
    conn.close()

def dodaj_u_bazu(profesor, naslov, start, end, boja):
    conn = sqlite3.connect('instrukcije.db')
    c = conn.cursor()
    c.execute('INSERT INTO termini (profesor, naslov, start, end, boja) VALUES (?, ?, ?, ?, ?)',
              (profesor, naslov, start, end, boja))
    conn.commit()
    conn.close()

def dohvati_termine():
    conn = sqlite3.connect('instrukcije.db')
    c = conn.cursor()
    c.execute('SELECT id, profesor, naslov, start, end, boja FROM termini')
    rows = c.fetchall()
    conn.close()
    return [{"id": r[0], "title": f"{r[1]}: {r[2]}", "start": r[3], "end": r[4], 
             "backgroundColor": r[5], "borderColor": r[5]} for r in rows]

def obrisi_termin(termin_id):
    conn = sqlite3.connect('instrukcije.db')
    c = conn.cursor()
    c.execute('DELETE FROM termini WHERE id = ?', (termin_id,))
    conn.commit()
    conn.close()

# --- INICIJALIZACIJA ---
init_db()
PROFESORI = {"Draženka": {"color": "#3D5AFE"}, "Sebastijan": {"color": "#FF5252"}}

st.title("📅 Raspored Instrukcija")

# --- SIDEBAR ---
with st.sidebar:
    st.header("Novi termin")
    profesor = st.selectbox("Profesor:", list(PROFESORI.keys()))
    
    # Europski format datuma u inputu
    datum = st.date_input("Datum:", datetime.now(), format="DD.MM.YYYY")
    
    # Time input je u Streamlitu prema zadanim postavkama sustava, ali ovdje definiramo početne vrijednosti
    v_pocetak = st.time_input("Početak (24h):", datetime.now().replace(minute=0, second=0))
    v_kraj = st.time_input("Kraj (24h):", datetime.now().replace(minute=0, second=0))
    naslov = st.text_input("Učenik/Predmet:")

    if st.button("Spremi u bazu", use_container_width=True):
        start_dt = datetime.combine(datum, v_pocetak)
        end_dt = datetime.combine(datum, v_kraj)

        if start_dt >= end_dt:
            st.error("Kraj mora biti nakon početka!")
        else:
            dogadaji = dohvati_termine()
            zauzeto = any(start_dt < datetime.fromisoformat(e["end"]) and end_dt > datetime.fromisoformat(e["start"]) for e in dogadaji)
            
            if zauzeto:
                st.warning("⚠️ Termin je već zauzet!")
            else:
                dodaj_u_bazu(profesor, naslov, start_dt.isoformat(), end_dt.isoformat(), PROFESORI[profesor]["color"])
                st.success("Spremljeno!")
                st.rerun()

# --- KALENDAR POSTAVKE (EUROPSKI STIL) ---
calendar_options = {
    "editable": False,
    "locale": "hr",  # Postavlja hrvatski jezik i 24h format
    "headerToolbar": {
        "left": "today prev,next",
        "center": "title",
        "right": "dayGridMonth,timeGridWeek,timeGridDay",
    },
    "slotLabelFormat": {
        "hour": "2-digit",
        "minute": "2-digit",
        "hour12": False  # Forsira 24h format na bočnoj skali
    },
    "eventTimeFormat": {
        "hour": "2-digit",
        "minute": "2-digit",
        "hour12": False  # Forsira 24h format na samim događajima
    },
    "initialView": "timeGridWeek",
    "firstDay": 1,  # Tjedan počinje s ponedjeljkom
    "slotMinTime": "07:00:00",
    "slotMaxTime": "21:00:00",
}

state = calendar(events=dohvati_termine(), options=calendar_options, key='calendar')

# --- LOGIKA BRISANJA ---
if state.get("eventClick"):
    eid = state["eventClick"]["event"]["id"]
    naslov_klika = state["eventClick"]["event"]["title"]
    st.info(f"Odabran termin: **{naslov_klika}**")
    if st.button("🗑️ Potvrdi brisanje"):
        obrisi_termin(eid)
        st.rerun()