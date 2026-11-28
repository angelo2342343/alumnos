import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from supabase import create_client

# Configuración de página y conexión a Supabase
st.set_page_config(page_title="CRUD Alumnos", layout="wide")
supabase = create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"])

st.title("Sistema CRUD de Alumnos")

# Menú lateral
opcion = st.sidebar.selectbox(
    "Selecciona una operación",
    ["Insertar", "Consultar", "Actualizar", "Eliminar", "Dashboard"],
)


# Función auxiliar para cargar datos
def obtener_datos():
  respuesta = supabase.table("alumnos").select("*").order("id").execute()
  return pd.DataFrame(respuesta.data)


# --- 1. INSERTAR ---
if opcion == "Insertar":
  st.subheader("Registrar nuevo alumno")
  with st.form("form_insertar", clear_on_submit=True):
    dni = st.text_input("DNI (8 dígitos)", max_chars=8)
    apellido_pat = st.text_input("Apellido Paterno")
    apellido_mat = st.text_input("Apellido Materno")
    nombre = st.text_input("Nombres")
    sexo = st.selectbox("Sexo", ["Masculino", "Femenino"])
    edad = st.number_input("Edad", min_value=1, max_value=120, step=1, value=18)

    submitted = st.form_submit_button("Guardar Alumno")
    if submitted:
      if len(dni) != 8 or not dni.isdigit():
        st.error("El DNI debe tener exactamente 8 dígitos numéricos.")
      elif not (apellido_pat and apellido_mat and nombre):
        st.error("Todos los campos de nombres y apellidos son obligatorios.")
      else:
        try:
          datos = {
              "dni": dni,
              "apellido_pat": apellido_pat.strip(),
              "apellido_mat": apellido_mat.strip(),
              "nombre": nombre.strip(),
              "sexo": sexo,
              "edad": int(edad),
          }
          supabase.table("alumnos").insert(datos).execute()
          st.success("Alumno registrado correctamente.")
        except Exception as e:
          st.error(f"Error al guardar: {e}")

# --- 2. CONSULTAR ---
elif opcion == "Consultar":
  st.subheader("Lista de alumnos registrados")
  df = obtener_datos()
  if not df.empty:
    st.dataframe(df, use_container_width=True)
  else:
    st.info("No hay registros en la base de datos.")

# --- 3. ACTUALIZAR ---
elif opcion == "Actualizar":
  st.subheader("Actualizar datos de un alumno")
  df = obtener_datos()
  if not df.empty:
    id_seleccionado = st.selectbox("Selecciona el ID del alumno", df["id"])
    alumno_actual = df[df["id"] == id_seleccionado].iloc[0]

    with st.form("form_actualizar"):
      dni = st.text_input("DNI", value=str(alumno_actual["dni"]), max_chars=8)
      apellido_pat = st.text_input(
          "Apellido Paterno", value=alumno_actual["apellido_pat"]
      )
      apellido_mat = st.text_input(
          "Apellido Materno", value=alumno_actual["apellido_mat"]
      )
      nombre = st.text_input("Nombres", value=alumno_actual["nombre"])
      sexo = st.selectbox(
          "Sexo",
          ["Masculino", "Femenino"],
          index=0 if alumno_actual["sexo"] == "Masculino" else 1,
      )
      edad = st.number_input(
          "Edad",
          min_value=1,
          max_value=120,
          step=1,
          value=int(alumno_actual["edad"]),
      )

      if st.form_submit_button("Actualizar Registro"):
        if len(dni) != 8 or not dni.isdigit():
          st.error("El DNI debe tener 8 dígitos numéricos.")
        else:
          try:
            cambios = {
                "dni": dni,
                "apellido_pat": apellido_pat.strip(),
                "apellido_mat": apellido_mat.strip(),
                "nombre": nombre.strip(),
                "sexo": sexo,
                "edad": int(edad),
            }
            supabase.table("alumnos").update(cambios).eq(
                "id", int(id_seleccionado)
            ).execute()
            st.success("Registro actualizado correctamente.")
          except Exception as e:
            st.error(f"Error al actualizar: {e}")
  else:
    st.info("No hay alumnos para actualizar.")

# --- 4. ELIMINAR ---
elif opcion == "Eliminar":
  st.subheader("Eliminar registro de alumno")
  df = obtener_datos()
  if not df.empty:
    st.dataframe(df[["id", "dni", "apellido_pat", "apellido_mat", "nombre"]])
    with st.form("form_eliminar"):
      id_eliminar = st.selectbox("Selecciona el ID a eliminar", df["id"])
      if st.form_submit_button("Eliminar Alumno"):
        try:
          supabase.table("alumnos").delete().eq(
              "id", int(id_eliminar)
          ).execute()
          st.success(f"Alumno con ID {id_eliminar} eliminado.")
        except Exception as e:
          st.error(f"Error al eliminar: {e}")
  else:
    st.info("No hay registros para eliminar.")

# --- 5. DASHBOARD (Gráficos de la pág. 22) ---
elif opcion == "Dashboard":
  st.subheader("Indicadores y Visualización de Alumnos")
  df = obtener_datos()

  if df.empty:
    st.warning("Registra algunos alumnos primero para visualizar los gráficos.")
  else:
    # Métricas superiores
    col_m1, col_m2, col_m3 = st.columns(3)
    col_m1.metric("Total de Alumnos", len(df))
    col_m2.metric("Edad Promedio", f"{df['edad'].mean():.1f} años")
    col_m3.metric(
        "Cantidad Mujeres / Hombres",
        f"{(df['sexo']=='Femenino').sum()} / {(df['sexo']=='Masculino').sum()}",
    )

    st.divider()
    col1, col2 = st.columns(2)

    # Gráfico 1: Distribución por Sexo (Gráfico circular)
    with col1:
      fig1, ax1 = plt.subplots(figsize=(5, 4))
      conteo_sexo = df["sexo"].value_counts()
      colores = [
          "#ff9999" if s == "Femenino" else "#66b3ff" for s in conteo_sexo.index
      ]
      ax1.pie(
          conteo_sexo,
          labels=conteo_sexo.index,
          autopct="%1.1f%%",
          colors=colores,
          startangle=90,
      )
      ax1.set_title("Distribución por Sexo")
      st.pyplot(fig1)

    # Gráfico 2: Cantidad de Alumnos por Edad (Gráfico de barras)
    with col2:
      fig2, ax2 = plt.subplots(figsize=(5, 4))
      conteo_edad = df["edad"].astype(int).value_counts().sort_index()
      ax2.bar(
          conteo_edad.index.astype(str), conteo_edad.values, color="#4da6a6"
      )
      ax2.set_title("Cantidad de Alumnos por Edad")
      ax2.set_xlabel("Edad")
      ax2.set_ylabel("Número de Alumnos")
      ax2.yaxis.get_major_locator().set_params(integer=True)
      st.pyplot(fig2)