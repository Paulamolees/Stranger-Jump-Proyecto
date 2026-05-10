# Importando datos de un Excel
import pandas
import numpy as np #Importar paquetes necesarios
fichero = "aceleracion.xlsx"
# funciona si el fichero esta en la misma carpeta
df = pandas.read_excel(fichero)
"""Objetivo 1"""
def Mat_obj1_AD(fichero):
    # funciona si el fichero esta en la misma carpeta
    df = pandas.read_excel(fichero)
    # Tomamos todas las filas de la primera columna
    tiempo = df.values[:,0].astype(float)
    # Ahora tomamos todas las filas de la columna 3 (la cuarta)
    # Esto cambia ade fichero en fichero, asi que comprueba primero que es la "aceleracion absoluta"
    aceleracion = df.values[:,4].astype(float)
    ace_x= df.values[:,1].astype(float) #Cogemos todas las filas de la columna ace_x
    ace_y= df.values[:,2].astype(float) #Cogemos todas las filas de la columna ace_y
    ace_z= df.values[:,3].astype(float) #Cogemos todas las filas de la columna ace_z
    return tiempo, aceleracion, ace_x, ace_y, ace_z
"""Objetivo 2"""

def Mat_obj2_FM(tiempo):
    #Calcula los Hz promediando los intervalos de tiempo.
    dt = np.mean(np.diff(tiempo))
    return 1.0 / dt

"""Objetivo 3"""
#Suavizado mediante la convolución que aplica la media móvil sobre la señal
def nucleo_media(n):
    return np.ones(n)/n

def filtro_media(v,n):
    return np.convolve(v,nucleo_media(n),mode='same')

def Mat_obj3_Sua(FM, aceleracion):
    ventana = int(FM / 20) #Sacamos el tamaño de la ventana con la frecuencia, a mayor frecuencia mayor ventana    
    return filtro_media(aceleracion, ventana) #Aplicamos el filtro de media móvil
"""Objetivo 4"""
# Lo llamamos FR de Fragmento en Reposo
def Mat_obj4_FR(ace, FM):
    # Calculamos la longitud de ventana segun la frecuencia dada
    n_reposo = int(0.5 * FM)
    # Calculamos las desviaciones tipicas de los valores en cada ventana
    # Lo hacemos solo en el primer segundo de la muestra
    stds = [np.std(ace[i:i+n_reposo]) for i in range(int(FM))]
    # Cogemos el indice que nos da el inicio de ventana con menor desviación tipica.
    idx_reposo = np.argmin(stds)
    return idx_reposo, n_reposo
"""Objetivo 5"""
# Es mejor que le pasemos la aceleracion ya suavizada,
# pero se puede utilizar con la aceleracion sin suavizar
# FM se refiere a la frecuencia de muestreo.
def Mat_obj5_GR(ace, FM):
    idx_reposo , n_reposo = Mat_obj4_FR(ace, FM)
    fragmento_reposo = ace[idx_reposo : idx_reposo + n_reposo]
    g_media = np.mean(fragmento_reposo)
    return g_media
"""Objetivo 6"""
# Primitiva Numerica utilizando Trapecios
from scipy.integrate import cumtrapz
# Entrada:
# variable: ndarray de dimension (N,) de la variable dependiente
# tiempo: ndarray de dimension (N,) de la variable independiente
# y0: valor inicial en tiempo[0] de la variable dependiente
# Devuelve
# y: ndarray de dimension (N,) con la primitiva.
def MAT_obj6_Integra(variable, tiempo, y0):
    return cumtrapz(variable,x=tiempo,initial=y0)

"""Objetivo 7"""

import numpy as np

# Funcion que devuelve el indice en el que se encuentra el inicio del salto.
def Mat_obj7_Puntos(aceleracion, tiempo):

    # Funcion del objetivo 2
    FM = Mat_obj2_FM(tiempo)

    # La funcion auxiliar del objetivo 4.
    indice, paso = Mat_obj4_FR(aceleracion, FM)

    # Usamos lo anterior para establecer los valores que consideramos reposo
    fragmento = aceleracion[indice: indice+paso]
    media = np.mean(fragmento)
    sigma = np.std(fragmento)

    # Ahora recorremos la muestra cada 0.05 segundos
    N = int(0.05 * FM)
    start_idx = 0

    for i in range(len(aceleracion) - N):
        if np.all(np.abs(aceleracion[i:i+N] - media) > 3 * sigma):
            start_idx = i
            break
    vel = Mat_obj6_Integra(aceleracion, tiempo, 0) #velocidad
    
    to = np.argmax(vel[s:]) + start_idx #despegue es el indice

    l = np.argmin(vel[to:]) + to #aterrizar

    tiem_air = tiempo[l] - tiempo[to] #Tiempo en el aire, tiempo- tiempo despegue

    return start_idx, to, l, tiem_air
"""Objetivo 8"""
def Mat_obj8_Altura(acel, tiempo):
    FM = Mat_obj2_FM(tiempo)
    
    # suavizar (usa tu O3)
    acel_suave = Mat_obj3_Sua(FM, acel)
    
    # quitar gravedad
    g = Mat_obj5_GR(acel_suave, FM)
    acel_corr = acel_suave - g
    
    # puntos clave
    s, to, l, tiem_air = Mat_obj7_Puntos(acel_suave, tiempo)
    
    # altura por tiempo de vuelo
    h_tiempo = g * (tiem_air**2) / 8
    
    #altura por velocidad
    vel = Mat_obj6_Integra(acel_corr, tiempo, 0)
    v_max = np.max(vel)
    h_vel = (v_max**2) / (2 * g)
    
    #altura por desplazamiento
    desp = Mat_obj6_Integra(vel, tiempo, 0)
    h_desp = np.max(desp) - desp[to]
    
    return h_tiempo, h_vel, h_desp
 