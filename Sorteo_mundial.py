import streamlit as st
import pandas as pd
import random

st.set_page_config(page_title="Simulador Sorteo Mundial", layout="wide")

st.title("🌍 Simulador del Sorteo del Mundial 2026")

# --- Subida del archivo Excel ---
uploaded_file = st.file_uploader("📂 Carga el archivo Excel con las columnas: Equipo, Ranking, Confederación, Bombo", type=["xlsx"])

if uploaded_file:
    equipos_df = pd.read_excel(uploaded_file)
    equipos_df = equipos_df.sort_values(by="Bombo")

    st.dataframe(equipos_df)

    # --- Inicializar session_state ---
    if "grupos" not in st.session_state:
        st.session_state.grupos = {chr(65 + i): [] for i in range(12)}  # A-L

        # Asignaciones fijas
        st.session_state.grupos["A"].append("MEXICO 🇲🇽")
        st.session_state.grupos["B"].append("CANADA 🇨🇦")
        st.session_state.grupos["D"].append("USA 🇺🇸")

    if "equipos_restantes" not in st.session_state:
        # Quitar equipos fijos del sorteo
        fijos = ["MEXICO", "CANADA", "Canadá", "Canada", "Estados Unidos", "USA", "United States"]
        st.session_state.equipos_restantes = equipos_df[~equipos_df["Equipo"].isin(fijos)].copy()

    if "equipo_actual" not in st.session_state:
        st.session_state.equipo_actual = None

    st.divider()

    # --- Layout en columnas ---
    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("🎲 Sorteo del siguiente equipo")

        # Si hay equipos pendientes
        if not st.session_state.equipos_restantes.empty:

            # Determinar el bombo actual
            bombo_actual = st.session_state.equipos_restantes["Bombo"].min()
            equipos_bombo = st.session_state.equipos_restantes.query("Bombo == @bombo_actual")

            # Si no hay equipo actual, sacar uno
            if st.session_state.equipo_actual is None:
                equipo_sorteado = equipos_bombo.sample(1).iloc[0]
                st.session_state.equipo_actual = equipo_sorteado

            equipo = st.session_state.equipo_actual
            st.markdown(f"### 🏳️ Equipo sorteado: **{equipo['Equipo']}** ({equipo['Confederación']})")
            st.markdown(f"**Ranking:** {equipo['Ranking']} | **Bombo:** {equipo['Bombo']}")

            # Grupos aún con cupo
            grupos_disponibles = [g for g, lista in st.session_state.grupos.items() if len(lista) < 4]

            # Seleccionar grupos posibles
            grupos_posibles = st.multiselect(
                "Selecciona los grupos a los que puede ir este equipo:",
                options=grupos_disponibles,
                default=grupos_disponibles,
                help="Selecciona uno o varios grupos posibles. Luego se sorteará entre ellos."
            )

            sortear = st.button("🎯 Sortear grupo entre los seleccionados")

            if sortear:
                if grupos_posibles:
                    grupo_asignado = random.choice(grupos_posibles)
                    st.session_state.grupos[grupo_asignado].append(equipo["Equipo"])
                    st.session_state.equipos_restantes = st.session_state.equipos_restantes.drop(equipo.name)
                    st.session_state.equipo_actual = None
                    st.success(f"🎉 {equipo['Equipo']} fue asignado al grupo **{grupo_asignado}**")
                else:
                    st.warning("⚠️ Debes seleccionar al menos un grupo antes de sortear.")

        else:
            st.success("✅ ¡El sorteo ha finalizado!")

    # --- Columna lateral con equipos restantes ---
    with col2:
        st.subheader(f"📋 Equipos restantes en el Bombo {bombo_actual}")
        if not st.session_state.equipos_restantes.empty:
            restantes_bombo = st.session_state.equipos_restantes.query("Bombo == @bombo_actual")
            st.dataframe(restantes_bombo[["Equipo", "Confederación", "Ranking"]].reset_index(drop=True))
        else:
            st.write("🎉 No quedan equipos por sortear.")

    st.divider()
    st.subheader("📊 Estado actual de los grupos")

    # Mostrar tabla con los grupos
    grupos_df = pd.DataFrame(dict([(k, pd.Series(v)) for k, v in st.session_state.grupos.items()]))
    st.dataframe(grupos_df.fillna(""))

    # Botón para reiniciar
    if st.button("🔁 Reiniciar sorteo"):
        st.session_state.clear()
        st.experimental_rerun()

