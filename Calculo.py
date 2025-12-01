#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Simulador de Demanda Vehicular en Zona Urbana 3D
Simula la densidad vehicular en un espacio tridimensional (x, y, z)
con parámetros ajustables de decaimiento y crecimiento vertical
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib import cm
import matplotlib.animation as animation

class SimuladorDemandaVehicular3D:
    """
    Clase principal para simular y visualizar la demanda vehicular en 3D
    """
    
    def __init__(self, grid_size=50, niveles=10):
        """
        Inicializa el simulador
        
        Args:
            grid_size: Tamaño de la cuadrícula (x, y)
            niveles: Número de niveles verticales (z)
        """
        self.grid_size = grid_size
        self.niveles = niveles
        
        # Parámetros ajustables
        self.decaimiento = 0.1
        self.crecimiento_vertical = 0.5
        self.nivel_actual = 0
        
        # Centros de alta demanda (zonas comerciales, intersecciones)
        self.centros = [
            {'x': 15, 'y': 15, 'z': 0, 'intensidad': 100},
            {'x': 35, 'y': 20, 'z': 2, 'intensidad': 80},
            {'x': 25, 'y': 35, 'z': 1, 'intensidad': 90},
            {'x': 10, 'y': 40, 'z': 0, 'intensidad': 70}
        ]
        
        # Generar mapa inicial
        self.mapa_demanda = None
        self.demanda_max = 0
        self.generar_mapa_demanda()
        
    def calcular_demanda(self, x, y, z):
        """
        Calcula la demanda vehicular en un punto específico
        
        Args:
            x, y, z: Coordenadas del punto
            
        Returns:
            Valor de demanda en el punto
        """
        demanda = 0
        
        for centro in self.centros:
            # Distancia euclidiana horizontal
            distancia_horizontal = np.sqrt(
                (x - centro['x'])**2 + (y - centro['y'])**2
            )
            
            # Distancia vertical
            distancia_vertical = abs(z - centro['z'])
            
            # Modelo de decaimiento exponencial
            influencia_horizontal = np.exp(-self.decaimiento * distancia_horizontal)
            influencia_vertical = np.exp(-self.crecimiento_vertical * distancia_vertical)
            
            demanda += centro['intensidad'] * influencia_horizontal * influencia_vertical
        
        # Añadir ruido aleatorio para simular variabilidad
        demanda += np.random.uniform(0, 10)
        
        return demanda
    
    def generar_mapa_demanda(self):
        """
        Genera el mapa completo de demanda para todos los niveles
        """
        self.mapa_demanda = np.zeros((self.niveles, self.grid_size, self.grid_size))
        
        for z in range(self.niveles):
            for y in range(self.grid_size):
                for x in range(self.grid_size):
                    self.mapa_demanda[z, y, x] = self.calcular_demanda(x, y, z)
        
        self.demanda_max = np.max(self.mapa_demanda)
    
    def visualizar_interactivo(self):
        """
        Crea la visualización interactiva con controles deslizantes
        """
        # Crear figura y ejes
        fig = plt.figure(figsize=(14, 8))
        fig.suptitle('Simulador de Demanda Vehicular en Zona Urbana 3D', 
                     fontsize=16, fontweight='bold')
        
        # Mapa de calor principal
        ax_mapa = plt.subplot(1, 2, 1)
        
        # Gráfico 3D
        ax_3d = plt.subplot(1, 2, 2, projection='3d')
        
        # Imagen inicial del mapa de calor
        im = ax_mapa.imshow(self.mapa_demanda[self.nivel_actual], 
                           cmap='hot', 
                           interpolation='bilinear',
                           vmin=0, 
                           vmax=self.demanda_max)
        
        ax_mapa.set_title(f'Mapa de Calor 2D - Nivel {self.nivel_actual}')
        ax_mapa.set_xlabel('Coordenada X')
        ax_mapa.set_ylabel('Coordenada Y')
        
        # Barra de color
        cbar = plt.colorbar(im, ax=ax_mapa)
        cbar.set_label('Densidad de Demanda Vehicular', rotation=270, labelpad=20)
        
        # Visualización 3D inicial
        self.actualizar_grafico_3d(ax_3d)
        
        # Ajustar espaciado
        plt.subplots_adjust(left=0.1, bottom=0.35, right=0.9, top=0.92)
        
        # Crear sliders
        ax_decaimiento = plt.axes([0.15, 0.20, 0.3, 0.03])
        ax_crecimiento = plt.axes([0.15, 0.15, 0.3, 0.03])
        ax_nivel = plt.axes([0.15, 0.10, 0.3, 0.03])
        
        slider_decaimiento = Slider(
            ax_decaimiento, 
            'Decaimiento\nHorizontal', 
            0.01, 0.5, 
            valinit=self.decaimiento,
            valstep=0.01
        )
        
        slider_crecimiento = Slider(
            ax_crecimiento, 
            'Decaimiento\nVertical', 
            0.01, 2.0, 
            valinit=self.crecimiento_vertical,
            valstep=0.01
        )
        
        slider_nivel = Slider(
            ax_nivel, 
            'Nivel Actual', 
            0, self.niveles - 1, 
            valinit=self.nivel_actual,
            valstep=1
        )
        
        # Botón de reinicio
        ax_reset = plt.axes([0.6, 0.10, 0.15, 0.04])
        btn_reset = Button(ax_reset, 'Reiniciar')
        
        # Funciones de actualización
        def actualizar(val):
            self.decaimiento = slider_decaimiento.val
            self.crecimiento_vertical = slider_crecimiento.val
            self.nivel_actual = int(slider_nivel.val)
            
            # Regenerar mapa con nuevos parámetros
            self.generar_mapa_demanda()
            
            # Actualizar imagen
            im.set_data(self.mapa_demanda[self.nivel_actual])
            im.set_clim(0, self.demanda_max)
            ax_mapa.set_title(f'Mapa de Calor 2D - Nivel {self.nivel_actual}')
            
            # Actualizar gráfico 3D
            ax_3d.clear()
            self.actualizar_grafico_3d(ax_3d)
            
            fig.canvas.draw_idle()
        
        def reiniciar(event):
            slider_decaimiento.reset()
            slider_crecimiento.reset()
            slider_nivel.reset()
        
        # Conectar eventos
        slider_decaimiento.on_changed(actualizar)
        slider_crecimiento.on_changed(actualizar)
        slider_nivel.on_changed(actualizar)
        btn_reset.on_clicked(reiniciar)
        
        # Añadir información de texto
        info_text = (
            f"Dimensiones: {self.grid_size}×{self.grid_size}×{self.niveles}\n"
            f"Centros de demanda: {len(self.centros)}\n"
            f"Modelo: Decaimiento exponencial"
        )
        plt.figtext(0.6, 0.2, info_text, fontsize=10, 
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.show()
    
    def actualizar_grafico_3d(self, ax):
        """
        Actualiza el gráfico 3D con los datos actuales
        
        Args:
            ax: Eje de matplotlib para el gráfico 3D
        """
        # Crear malla de coordenadas
        X = np.arange(0, self.grid_size, 5)
        Y = np.arange(0, self.grid_size, 5)
        X, Y = np.meshgrid(X, Y)
        
        # Obtener valores de demanda para la superficie
        Z_valores = np.zeros_like(X, dtype=float)
        for i in range(len(X)):
            for j in range(len(X[0])):
                Z_valores[i, j] = self.mapa_demanda[self.nivel_actual, Y[i,j], X[i,j]]
        
        # Crear superficie 3D
        surf = ax.plot_surface(X, Y, Z_valores, 
                              cmap='hot',
                              linewidth=0, 
                              antialiased=True,
                              alpha=0.8)
        
        # Añadir puntos de centros de demanda
        for centro in self.centros:
            if abs(centro['z'] - self.nivel_actual) <= 1:
                ax.scatter([centro['x']], [centro['y']], 
                          [self.mapa_demanda[self.nivel_actual, centro['y'], centro['x']]],
                          color='blue', s=100, marker='o')
        
        ax.set_xlabel('Coordenada X')
        ax.set_ylabel('Coordenada Y')
        ax.set_zlabel('Demanda')
        ax.set_title(f'Vista 3D - Nivel {self.nivel_actual}')
        ax.view_init(elev=30, azim=45)
    
    def exportar_datos(self, filename='demanda_vehicular.npy'):
        """
        Exporta los datos del mapa de demanda a un archivo
        
        Args:
            filename: Nombre del archivo de salida
        """
        np.save(filename, self.mapa_demanda)
        print(f"Datos exportados a {filename}")
    
    def generar_reporte(self):
        """
        Genera un reporte estadístico del mapa de demanda
        """
        print("\n" + "="*50)
        print("REPORTE DE DEMANDA VEHICULAR")
        print("="*50)
        print(f"\nDimensiones del espacio: {self.grid_size} × {self.grid_size} × {self.niveles}")
        print(f"Parámetro de decaimiento horizontal: {self.decaimiento}")
        print(f"Parámetro de decaimiento vertical: {self.crecimiento_vertical}")
        print(f"\nEstadísticas de demanda:")
        print(f"  - Demanda máxima: {self.demanda_max:.2f}")
        print(f"  - Demanda mínima: {np.min(self.mapa_demanda):.2f}")
        print(f"  - Demanda promedio: {np.mean(self.mapa_demanda):.2f}")
        print(f"  - Desviación estándar: {np.std(self.mapa_demanda):.2f}")
        print(f"\nCentros de alta demanda: {len(self.centros)}")
        for i, centro in enumerate(self.centros, 1):
            print(f"  {i}. Posición ({centro['x']}, {centro['y']}, {centro['z']}) - "
                  f"Intensidad: {centro['intensidad']}")
        print("="*50 + "\n")


# Función principal para ejecutar el simulador
def main():
    """
    Función principal que ejecuta el simulador
    """
    print("Iniciando Simulador de Demanda Vehicular 3D...")
    print("Generando mapa de demanda...")
    
    # Crear instancia del simulador
    simulador = SimuladorDemandaVehicular3D(grid_size=50, niveles=10)
    
    # Generar reporte
    simulador.generar_reporte()
    
    # Exportar datos (opcional)
    # simulador.exportar_datos('demanda_vehicular.npy')
    
    # Mostrar visualización interactiva
    print("Abriendo visualización interactiva...")
    print("Usa los controles deslizantes para ajustar los parámetros.")
    simulador.visualizar_interactivo()


# Ejecutar el programa
if __name__ == "__main__":
    main()