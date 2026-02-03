import streamlit as st
import pandas as pd
import random
from streamlit_gsheets import GSheetsConnection

# --- 1. CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="SoulMatch Real", page_icon="💘", layout="wide")

# URL de tu Google Sheet (Asegúrate de que el acceso sea "Cualquier persona con el enlace")
# REEMPLAZA ESTE LINK POR EL TUYO
SHEET_URL = "https://docs.google.com/spreadsheets/d/TU_ID_DE_HOJA_AQUI/edit?usp=sharing"

# Conexión a la base de datos
conn = st.connection("gsheets", type=GSheetsConnection)

CUESTIONARIO = {
    "q1": "¿Te gusta salir de fiesta los fines de semana?",
    "q2": "¿Eres más de perros (0) o gatos (1)?",
    "q3": "¿Es la política un tema importante para ti?",
    "q4": "¿Disfrutas los videojuegos?",
    "q5": "¿Te consideras una persona introvertida?",
    "q6": "¿Te gusta cocinar?",
    "q7": "¿Buscas aventuras al aire libre?"
}

# --- 2. LÓGICA DE COMPATIBILIDAD ---
def calcular_compatibilidad(resp_user, resp_candidato):
    coincidencias = 0
    for i in range(len(resp_user)):
        dif = abs(int(resp_user[i]) - int(resp_candidato[i]))
        if dif == 0: coincidencias += 1
        elif dif == 1: coincidencias += 0.5
    return round((coincidencias / len(resp_user)) * 100)

# --- 3. INTERFAZ (SIDEBAR) ---
with st.sidebar:
    st.header("👤 Tu Perfil Real")
    mi_nombre = st.text_input("Nombre Completo", placeholder="Ej: Juan Pérez")
    mi_edad = st.number_input("Edad", 18, 99, 20)
    mi_modo = st.selectbox("Busco", ["Amistad", "Pareja", "Ambos"])
    mi_bio = st.text_area("Breve biografía", "¡Hola! Quiero conocer gente.")
    
    st.divider()
    st.subheader("🧩 Test de Compatibilidad")
    mis_respuestas = []
    for i, (key, preg) in enumerate(CUESTIONARIO.items()):
        res = st.select_slider(preg, options=[0, 1, 2], value=1, key=f"user_{key}")
        mis_respuestas.append(res)
    
    boton_registro = st.button("🚀 Registrarme y Buscar", type="primary")

# --- 4. ÁREA PRINCIPAL ---
st.title("💖 SoulMatch: Conexiones Reales")

if boton_registro:
    if not mi_nombre or mi_nombre == "Visitante":
        st.error("Por favor, ingresa tu nombre real para continuar.")
    else:
        # A. GUARDAR DATOS EN GOOGLE SHEETS
        nuevo_usuario = {
            "nombre": mi_nombre,
            "edad": mi_edad,
            "busca": mi_modo,
            "bio": mi_bio,
            "q1": mis_respuestas[0], "q2": mis_respuestas[1], "q3": mis_respuestas[2],
            "q4": mis_respuestas[3], "q5": mis_respuestas[4], "q6": mis_respuestas[5],
            "q7": mis_respuestas[6]
        }
        
        try:
            # Leer datos actuales
            df_existente = conn.read(spreadsheet=SHEET_URL)
            # Añadir nuevo y actualizar
            df_actualizado = pd.concat([df_existente, pd.DataFrame([nuevo_usuario])], ignore_index=True)
            conn.update(spreadsheet=SHEET_URL, data=df_actualizado)
            st.success("¡Tu perfil ha sido guardado en la base de datos!")
        except:
            st.error("Error al conectar con la base de datos. Revisa el link de Google Sheets.")

        # B. MOSTRAR RESULTADOS REALES
        st.subheader("Gente compatible contigo ahora mismo:")
        
        try:
            db_real = conn.read(spreadsheet=SHEET_URL)
            resultados = []

            for _, fila in db_real.iterrows():
                # Evitar mostrarse a uno mismo
                if fila['nombre'] == mi_nombre:
                    continue
                
                # Filtro de Intención
                match_valido = (mi_modo == "Ambos" or fila['busca'] == "Ambos" or mi_modo == fila['busca'])
                
                if match_valido:
                    resp_candidato = [fila['q1'], fila['q2'], fila['q3'], fila['q4'], fila['q5'], fila['q6'], fila['q7']]
                    
                    # REGLA JONATHÁN TINEO
                    nombre_limpio = mi_nombre.strip().lower()
                    if nombre_limpio in ["jonathán tineo", "jonathan tineo"]:
                        score = 0
                    else:
                        score = calcular_compatibilidad(mis_respuestas, resp_candidato)
                    
                    resultados.append({**fila, "score": score})

            # Mostrar en tarjetas
            if resultados:
                resultados = sorted(resultados, key=lambda x: x['score'], reverse=True)
                cols = st.columns(3)
                for i, persona in enumerate(resultados[:12]):
                    with cols[i % 3]:
                        with st.container(border=True):
                            st.subheader(f"{persona['nombre']}, {persona['edad']}")
                            st.progress(persona['score']/100, text=f"{persona['score']}% match")
                            st.write(f"_{persona['bio']}_")
                            st.caption(f"Busca: {persona['busca']}")
            else:
                st.info("Aún no hay más personas registradas. ¡Sé el primero!")
        except:
            st.warning("No se pudieron cargar los perfiles de otros usuarios.")

else:
    st.info("👈 Registra tu perfil en la izquierda para aparecer en la lista y ver tus matches.")