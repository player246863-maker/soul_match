import streamlit as st
import pandas as pd
import random

# --- 1. CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="SoulMatch Real", page_icon="💘", layout="wide")

# URL de tu Google Sheet (Asegúrate de que el acceso sea "Cualquier persona con el enlace")
# REEMPLAZA ESTE LINK POR EL TUYO
SHEET_URL = "TU_LINK_DE_GOOGLE_SHEETS_AQUI"

# --- 2. CUESTIONARIO AMPLIADO (17 PREGUNTAS) ---
CUESTIONARIO = {
    "q1": "¿Te gusta salir de fiesta los fines de semana?",
    "q2": "¿Eres más de perros (0) o gatos (2)?",
    "q3": "¿Es la política un tema importante para ti?",
    "q4": "¿Disfrutas los videojuegos?",
    "q5": "¿Te consideras una persona introvertida?",
    "q6": "¿Te gusta cocinar?",
    "q7": "¿Buscas aventuras al aire libre?",
    "q8": "¿Prefieres la playa (0) o la montaña (2)?",
    "q9": "¿Te gusta leer libros con frecuencia?",
    "q10": "¿Eres una persona madrugadora?",
    "q11": "¿Te gusta el cine de terror?",
    "q12": "¿Consideras importante el ejercicio físico?",
    "q13": "¿Te gusta viajar a países desconocidos?",
    "q14": "¿Eres más de café (0) o de té (2)?",
    "q15": "¿Te gusta la música a todo volumen?",
    "q16": "¿Crees en el horóscopo?",
    "q17": "¿Te gustaría tener hijos en el futuro?"
}

# --- 3. LÓGICA DE COMPATIBILIDAD ---
def calcular_compatibilidad(resp_user, resp_candidato):
    coincidencias = 0
    for i in range(len(resp_user)):
        # Convertimos a int por seguridad
        u = int(resp_user[i])
        c = int(resp_candidato[i])
        dif = abs(u - c)
        if dif == 0: coincidencias += 1
        elif dif == 1: coincidencias += 0.5
    return round((coincidencias / len(resp_user)) * 100)

# --- 4. INTERFAZ (SIDEBAR) ---
with st.sidebar:
    st.header("👤 Tu Perfil Real")
    mi_nombre = st.text_input("Nombre Completo", placeholder="Ej: Juan Pérez")
    mi_edad = st.number_input("Edad", 18, 99, 20)
    mi_modo = st.selectbox("Busco", ["Amistad", "Pareja", "Ambos"])
    mi_bio = st.text_area("Breve biografía", "¡Hola! Quiero conocer gente.")
    
    st.divider()
    st.subheader("🧩 Test de Compatibilidad")
    st.caption("0 = No/Bajo | 1 = A veces/Medio | 2 = Sí/Alto")
    
    mis_respuestas = []
    for key, preg in CUESTIONARIO.items():
        res = st.select_slider(preg, options=[0, 1, 2], value=1, key=f"user_{key}")
        mis_respuestas.append(res)
    
    boton_registro = st.button("🚀 Registrarme y Buscar", type="primary")

# --- 5. ÁREA PRINCIPAL ---
st.title("💖 SoulMatch: Conexiones Reales")

if boton_registro:
    if not mi_nombre or mi_nombre == "Visitante":
        st.error("Por favor, ingresa tu nombre real para continuar.")
    else:
        # A. LECTURA DE DATOS (Método Público)
        try:
            csv_url = SHEET_URL.split("/edit")[0] + "/export?format=csv"
            db_real = pd.read_csv(csv_url)
            st.success("¡Datos cargados correctamente!")
            
            # B. MOSTRAR RESULTADOS
            st.subheader("Gente compatible contigo ahora mismo:")
            
            resultados = []
            for _, fila in db_real.iterrows():
                # Evitar mostrarse a uno mismo
                if str(fila['nombre']).lower() == mi_nombre.lower():
                    continue
                
                # Filtro de Intención
                match_valido = (mi_modo == "Ambos" or fila['busca'] == "Ambos" or mi_modo == fila['busca'])
                
                if match_valido:
                    # Extraer respuestas (columnas q1 a q17)
                    resp_candidato = [fila[f'q{i}'] for i in range(1, 18)]
                    
                    # REGLA JONATHÁN TINEO
                    nombre_limpio = mi_nombre.strip().lower()
                    if nombre_limpio in ["jonathán tineo", "jonathan tineo"]:
                        score = 0
                    else:
                        score = calcular_compatibilidad(mis_respuestas, resp_candidato)
                    
                    resultados.append({**fila, "score": score})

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

            # NOTA SOBRE EL REGISTRO:
            st.info("⚠️ Nota: Para que otros te vean, debes añadir tus datos a la hoja de Google Sheets.")
            
        except Exception as e:
            st.error(f"Error al conectar: {e}")

else:
    st.info("👈 Registra tu perfil en la izquierda para ver tus matches.")
