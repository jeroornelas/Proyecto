import tkinter as tk
import csv
import math   # <- NUEVO: para seno y coseno
import os
import random 
from tkinter import messagebox

#Ventana:
ventana = tk.Tk()
ventana.title("Proyecto de minijuego golf")
ventana.geometry("600x490")

#Lienzo:
lienzo = tk.Canvas(ventana, width=600, height=400, bg="green")
lienzo.grid(row=1, sticky="nsew")


# constantes inciales
ancho = 600
alto = 400

bola_radio = 10 # radio de la bola para tener en cuenta para el hoyo
hoyo_radio = 15 # radio del hoyo, un poco más grande que la bola

bola_inicio = (55,210) # centro inicial de la bola
hoyo_centro = (515,135) # centro del hoyo 

potencia_min = 1
potencia_max = 10

vel_max = 15 # velocidad máxima con paso  o pixel con potencia 10
rozamiento = 0.980 # facto de rozamiento por cada paso 

umbral_parada = 0.3 # si la rapidez baja de aquí, se detiene
vel_max_hoyo = 4 # si llega más rápido que esto, pasa de largo

paso_ms = 20 # milisegundos entre pasos del after
# -----------------------------------------------
archivo_registro = "registro_golf.csv"

jugador = []
tiros = 0
potencia_tiro = 5 # aparición de la flecha a la mitad 
etiqueta_info = None

jugando = False            # NUEVO: se vuelve True al presionar "Jugar"
apuntando = False          # NUEVO: se vuelve True al hacer click en la bola

# Estado del movimiento de la bola
vx = 0 # vector de movimiento de la bola horizontalmente (eje x)
vy = 0 # vector de movimiento de la bola vertical (eje y)
moviendose = False # en caso de moverse pasa a True


# Datos de la flecha (NUEVO)
centro_x = 55      # centro de la bola
centro_y = 210
angulo = 0        
largo_min = 20
largo_max = 150
# El largo inicial se va a derivar de la potencia puesta (5)
largo = largo_min + (potencia_tiro - potencia_min) * (largo_max - largo_min) / (potencia_max - potencia_min)# largo de la linea = potencia

logros_desbloqueados = {}
id_logro = None #Guarda el id del logro para que no se repita


# ------------------- FUNCIONES ------------------------
def calcular_largo():
    return largo_min + (potencia_tiro - potencia_min) * (largo_max - largo_min) / (potencia_max - potencia_min)
    
def actualizar_info():
    # mantiene el label del Jugador, Tiros, Potencia sincronizados
    if etiqueta_info is not None:
        nombre = jugador[-1]["nombre"] if jugador else "-"
        etiqueta_info.config(text=f"Jugador: {nombre} · Tiros: {tiros} · Potencia: {potencia_tiro}")
        

def jugar():
    global jugando, apuntando, jugador, tiros, angulo, potencia_tiro, largo
    
    apuntando = False
    lienzo.itemconfig(direccion, state="hidden")   # la flecha se oculta hasta hacer click en la bola
    lienzo.itemconfig(flecha, state="hidden")
    lienzo.focus_set()                             # saca el foco de los campos de texto
    
    # validar
    nombre = guardar_nombre.get().strip()
    cedula = guardar_cedula.get().strip()
    
    if not nombre:
        messagebox.showerror("Error", "El nombre no puede estar vacío.")
        return
    if not nombre.replace(" ", "").isalpha(): #¿es alfabético?
        messagebox.showerror("Error", "El nombre solo puede contener letras y espacios")
        return
    if not cedula:
        messagebox.showerror("Error", "La cédula no puede estar vacía")
        return
    if not cedula.isdigit():
        messagebox.showerror("Error", "La cédula debe contener solo números")
        return
    
    # Reemplazar jugador anterior 
    jugando = True
    jugador = [{"nombre": nombre, "cedula": cedula}]
    
    # Reset completo del juego
    apuntando = False
    tiros = 0
    angulo = 0
    potencia_tiro = 5
    largo = calcular_largo()

    logros_desbloqueados.clear()
    etiqueta_logro.config(text="")

    reset_bola()
    actualizar_info()
    

def actualizar_flecha():
    # Convierte el angulo a radianes y calcula donde queda la punta de la linea
    rad = math.radians(angulo)
    x2 = centro_x + largo * math.cos(rad)
    y2 = centro_y - largo * math.sin(rad)      # menos, porque en el lienzo "y" crece hacia abajo

    # Punta del triangulo: un poco mas alla del final de la linea
    punta_x = centro_x + (largo + 10) * math.cos(rad)
    punta_y = centro_y - (largo + 10) * math.sin(rad)

    # Base del triangulo: dos puntos a los lados del final de la linea (perpendiculares)
    base1_x = x2 + 4 * math.sin(rad)
    base1_y = y2 + 4 * math.cos(rad)
    base2_x = x2 - 4 * math.sin(rad)
    base2_y = y2 - 4 * math.cos(rad)

    # El origen (centro de la bola) nunca cambia
    lienzo.coords(direccion, centro_x, centro_y, x2, y2)
    lienzo.coords(flecha, base1_x, base1_y, punta_x, punta_y, base2_x, base2_y)

    actualizar_info()
    # # cambio al de bryan se muestra la potencia real
    # if etiqueta_potencia is not None:
    #     etiqueta_potencia.config(text=f"Potencia: {potencia_tiro}")
        
        

def click_bola(evento):
    global apuntando, angulo, centro_x, centro_y
    # No se puede apuntar si no está jugando o si la bola se está moviendo
    if not jugando or moviendose:                      # si no se ha presionado "Jugar", no hace nada
        return
    
    x1, y1, x2, y2 = lienzo.coords(bola)
    if x1 <= evento.x <= x2 and y1 <= evento.y <= y2:   # el click cayó dentro de la bola
        
        # actualiza el centro por si la bola ya se movió
        centro_x = (x1 + x2) / 2
        centro_y = (y1 + y2) / 2
        
        # la flecha inicia apuntando en cualquier direccion
        angulo = random.randint(0, 360)

        apuntando = True
        lienzo.itemconfig(direccion, state="normal")    # muestra la flecha
        lienzo.itemconfig(flecha, state="normal")
        actualizar_flecha()

def apuntar(evento):
    global angulo, largo, potencia_tiro
    if not apuntando:                    # solo se puede apuntar después de hacer click en la bola
        return
    
    if evento.keysym == "Left":
        angulo = (angulo + 5) % 360                     # gira hacia la izquierda
    elif evento.keysym == "Right":
        angulo = (angulo - 5) % 360                       # gira hacia la derecha
    elif evento.keysym == "Up" and potencia_tiro <potencia_max:
        potencia_tiro += 1
        # el largo se recalcula a partir de la potencia
        largo = calcular_largo()                       # mas potencia
    elif evento.keysym == "Down" and potencia_tiro > potencia_min:
        potencia_tiro -= 1
        # el largo se recalcula a partir de la potencia
        largo = calcular_largo()  # menos potencia
        
    actualizar_flecha()


def disparar(evento=None):
    """ Recordatorio: con la Barra espaciadora sale la bola con la potencia elegida"""
    global vx, vy, moviendose, apuntando, tiros
    if not jugando or moviendose or not apuntando:
        return
    
    # Velocidad proporcional a la potencia "anteriormente dada"
    rapidez = potencia_tiro * (vel_max / potencia_max)
    rad = math.radians(angulo) # radianes
    vx = rapidez * math.cos(rad) # avanza a la derecha
    vy = -rapidez * math.sin(rad) # signo negativo: "y" crece hacia abajo
    
    moviendose = True
    apuntando = False
    tiros += 1
    
    lienzo.itemconfig(direccion, state="hidden")
    lienzo.itemconfig(flecha, state="hidden")
    
    actualizar_info()
    mover_pelota()
    
    
def mover_pelota():
    """ paso de animación: mover, rebotar, rozar y detectar hoyo""" 
    global vx, vy, moviendose
    if not moviendose:
        return
    
    # 1. Avanzar
    lienzo.move(bola, vx, vy)
    
    # 2. Rebotes en los cuatro bordes
    x1, y1, x2, y2 = lienzo.coords(bola)
    if x1 < 0:
        lienzo.move(bola, -x1, 0)
        vx = -vx
    elif x2 > ancho: 
        lienzo.move(bola, ancho -x2, 0)
        vx = -vx
    
    if y1 < 0:
        lienzo.move(bola, 0, -y1)
        vy = -vy
    elif y2 > alto:
        lienzo.move(bola, 0, alto -y2)
        vy = -vy
        
    # 3. ¿Entró al hoyo?
    # detectar centro de la bola
    x1, y1, x2, y2 = lienzo.coords(bola)
    cx = (x1 + x2) / 2 
    cy = (y1 + y2) / 2
    # uso del teorema de pitágoras para encontrar la distancia entre dos puntos para encontrar el hoyo 
    # .hypot (Hipotenusa)
    distancia = math.hypot(cx - hoyo_centro[0], cy - hoyo_centro[1])
    rapidez = math.hypot(vx, vy)
    
    """ para que más de la mitad de la bola esté dentro, se debe tener en cuenta que el centro dentro del radio del hoyo equivale a que >50% del área de la bola quede dentro, si llega muy rápido (rapidez >= vel_max_hoyo) pasa de largo, así que...
    """
    if distancia < hoyo_radio and rapidez < vel_max_hoyo:
        embocar()
        return
    
    # 4. rozamiento (rozamiento progresivo)
    vx *= rozamiento
    vy *= rozamiento
    
    # 5. ¿Casi quieta? -> detener
    if math.hypot(vx, vy) < umbral_parada:
        vx = 0
        vy = 0
        moviendose = False
        return
    
    # 6. siguiente moviemiento
    ventana.after(paso_ms, mover_pelota)


def guardar_registro():
    # agregar una fila para cedula, nombre, tiros en el archivo csv
    if not jugador:
        return
    nombre = jugador[-1]["nombre"]
    cedula = jugador[-1]["cedula"]
    
    # encabezado solo si el archivo no existe o está vacío
    archivo_nuevo = (not os.path.exists(archivo_registro)) or os.path.getsize(archivo_registro) == 0
    
    with open(archivo_registro, "a", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=["cedula", "nombre", "tiros"])
        if archivo_nuevo:
            escritor.writeheader()
        escritor.writerow({"cedula": cedula, "nombre": nombre, "tiros": tiros})

def desbloquear_logro(clave, texto):
    """Muestra los logros abajo y los deja ahi hasta presionar jugar"""
    if clave in logros_desbloqueados:
        return
    logros_desbloqueados[clave] = texto
    etiqueta_logro.config(text="★ Logros: " + "  ·  ".join(logros_desbloqueados.values()))
def embocar():
    """Aquí se maneja el evento de meter la bola en el hoyo"""
    global moviendose, vx, vy, tiros
    
    moviendose = False
    vx = vy = 0
    
    nombre = jugador[-1]["nombre"] if jugador else ""
    
    # guardar el hoyo antes de resetear los tiros
    guardar_registro()
    
    if tiros == 1:
        messagebox.showinfo("¡ HOYO EN UNOOOOOOOOO !", f"¡Increíble lo que hiciste, {nombre}!, \n!Hoyo en uno!")
    elif tiros == 7:
        messagebox.showinfo("¡ HOYO SIX SEVEN !", f" LOGRO SIX SEVEN\n\n{nombre} falló 6 y embocó en el 7.")
    else:
        messagebox.showinfo("¡Hoyo!", f"{nombre} embocó en {tiros} tiros") 

    # Logros: salen después de cerrar la ventana, y antes de poner tiros en 0
    if tiros == 1:
        desbloquear_logro("hoyo_en_uno", "Hoyo en uno")
    if tiros == 7:
        desbloquear_logro("six_seven", "SIX SEVEN")
    if tiros >= 10:
        desbloquear_logro("paciencia", "Paciencia infinita (10+ tiros)")
        
    reset_bola()
    tiros = 0
    actualizar_info()
    
    

def reset_bola():
    """Reinicia la bola al punto de inicio"""
    global vx, vy, moviendose
    vx = 0
    vy = 0
    moviendose = False
    x, y = bola_inicio
    lienzo.coords(bola, x-bola_radio, y - bola_radio, x + bola_radio, y+ bola_radio)
# ----------------------------------------------------------------------
#Figuras:
bola = lienzo.create_oval(45,200, 65,220, fill="white")

#-----Flecha-----
direccion = lienzo.create_line(55,210, 55,140, fill="red", width=3)
flecha = lienzo.create_polygon(51,140, 55,130, 59,140, fill="red")
lienzo.itemconfig(direccion, state="hidden")   # NUEVO: la flecha empieza oculta
lienzo.itemconfig(flecha, state="hidden")
#----------------

hoyo = lienzo.create_oval(500,120, 530,150, fill="black")
poste = lienzo.create_line(515,135, 515,70, fill="black", width=4)
bandera = lienzo.create_polygon(515,95, 515,70, 550,82, fill="red", outline="black")

marco_1 = tk.Frame(ventana)
marco_1.grid(row=0, column=0, sticky="nsew")
nombre = tk.Label(marco_1, text="Nombre:", font=("Arial", 10)).grid(row=0, column=0, sticky="nsw")
guardar_nombre = tk.Entry(marco_1)
guardar_nombre.grid(row=0, column=1, sticky="nsew")
cedula = tk.Label(marco_1, text="Cédula", font=("Arial", 10)).grid(row=0, column=2, sticky="nsew")
guardar_cedula = tk.Entry(marco_1)
guardar_cedula.grid(row=0, column=3, sticky="nsew")
btn_jugar = tk.Button(marco_1, text="Jugar", command=jugar)
btn_jugar.grid(row=0, column=5, sticky="nsew")


etiqueta_info = tk.Label( ventana, text="Jugador: - · Tiros: - · Potencia: -", font=("Arial", 10))
etiqueta_info.grid(row=2, column=0, sticky="w", padx=10, pady=4)
etiqueta_logro = tk.Label(ventana, text="", font=("Arial", 10, "bold"), fg="goldenrod")
etiqueta_logro.grid(row=3, column=0, sticky="w", padx=10)

# --------- Binds-Eventos --------------
#Click para empezar a apuntar:
lienzo.bind("<Button-1>", click_bola)
#Apuntado:
ventana.bind("<Key>", apuntar)
# Disparo
ventana.bind("<space>", disparar)

ventana.mainloop()
