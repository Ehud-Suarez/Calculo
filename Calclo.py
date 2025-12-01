#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Simulador de Flujo Vehicular en Carretera 3D - CORREGIDO
Visualización limpia con 2 mapas: 2D y 3D con mapa de calor mejorado
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from mpl_toolkits.mplot3d import Axes3D
from matplotlib import cm
import threading

class SimuladorFlujosCarretera:
    """
    Simulador de flujos vehiculares en carretera con visualización 3D mejorada
    """
    
    def __init__(self, longitud=100, carriles=6, niveles=10):
        """
        Inicializa el simulador
        """
        self.longitud = longitud
        self.carriles = carriles
        self.niveles = niveles
        self.nivel_actual = 0
        
        # Puntos de control de flujo
        self.puntos_control = [
            {'km': 10, 'carril': 3, 'flujo': 500, 'nombre': 'Entrada Norte'},
            {'km': 25, 'carril': 3, 'flujo': 700, 'nombre': 'Zona Industrial'},
            {'km': 45, 'carril': 3, 'flujo': 400, 'nombre': 'Peaje Central'},
            {'km': 60, 'carril': 3, 'flujo': 850, 'nombre': 'Cruce Principal'},
            {'km': 80, 'carril': 3, 'flujo': 600, 'nombre': 'Salida Sur'},
            {'km': 95, 'carril': 3, 'flujo': 300, 'nombre': 'Zona Residencial'}
        ]
        
        # Umbrales de flujo
        self.FLUJO_OPTIMO = 600
        self.FLUJO_MODERADO = 400
        self.FLUJO_BAJO = 200
        
        # Pre-calcular coordenadas
        self.X, self.Y = np.meshgrid(
            np.arange(self.longitud),
            np.arange(self.carriles)
        )
        
        # Referencias para barras de color (evitar duplicación)
        self.cbar_2d = None
        self.cbar_3d = None
        
        # Generar mapa de flujos
        self.mapa_flujos = None
        self.flujo_max = 1000
        self.generar_mapa_flujos()
        
    def generar_mapa_flujos(self):
        """
        Genera el mapa de flujos vehiculares usando vectorización
        """
        self.mapa_flujos = np.zeros((self.niveles, self.carriles, self.longitud))
        
        for nivel in range(self.niveles):
            # Factor temporal (hora del día)
            factor_temporal = 0.5 + 0.5 * np.sin(nivel * np.pi / 6)
            
            for carril in range(self.carriles):
                flujos_carril = np.zeros(self.longitud)
                
                # Interpolación gaussiana entre puntos
                for punto in self.puntos_control:
                    km_actual = punto['km']
                    flujo_actual = punto['flujo'] * factor_temporal
                    
                    kms = np.arange(self.longitud)
                    distancias = np.abs(kms - km_actual)
                    influencias = np.exp(-(distancias**2) / 100)
                    flujos_carril += flujo_actual * influencias
                
                # Variación entre carriles
                factor_carril = 1.0 - abs(carril - self.carriles/2) * 0.15
                flujos_carril *= factor_carril
                
                # Variabilidad realista
                ruido = np.random.uniform(-30, 30, self.longitud)
                flujos_carril += ruido
                
                # Limitar entre 0 y 1000
                flujos_carril = np.clip(flujos_carril, 0, 1000)
                
                self.mapa_flujos[nivel, carril, :] = flujos_carril
    
    def obtener_color_flujo(self, flujo):
        """
        Determina color según flujo vehicular
        """
        if flujo > self.FLUJO_OPTIMO + 200:
            return (0.8, 0.1, 0.1), 'CONGESTIÓN'
        elif flujo >= self.FLUJO_OPTIMO:
            return (0.2, 0.8, 0.2), 'ÓPTIMO'
        elif flujo >= self.FLUJO_MODERADO:
            return (1.0, 0.9, 0.2), 'MODERADO'
        elif flujo >= self.FLUJO_BAJO:
            return (1.0, 0.6, 0.1), 'BAJO'
        else:
            return (0.5, 0.5, 0.5), 'MUY BAJO'
    
    def visualizar_interactivo(self):
        """
        Interfaz interactiva con 2 mapas: 2D y 3D mejorado
        """
        # Crear figura con tamaño adecuado
        self.fig = plt.figure(figsize=(18, 9))
        self.fig.suptitle('🚗 Simulador de Flujo Vehicular en Carretera 3D 🚗', 
                     fontsize=18, fontweight='bold')
        
        # Crear grid simple: 2 paneles principales
        gs = self.fig.add_gridspec(1, 2, left=0.08, right=0.95, bottom=0.38, 
                             top=0.88, wspace=0.30)
        
        # Panel 2D - Mapa de calor
        self.ax_2d = self.fig.add_subplot(gs[0, 0])
        
        # Panel 3D - Vista tridimensional mejorada
        self.ax_3d = self.fig.add_subplot(gs[0, 1], projection='3d')
        
        # Dibujar visualizaciones iniciales
        self.dibujar_mapa_2d()
        self.dibujar_mapa_3d_mejorado()
        
        # Crear sliders de control
        self.sliders = []
        y_pos = 0.29
        
        for i, punto in enumerate(self.puntos_control):
            ax_slider = plt.axes([0.12, y_pos, 0.35, 0.018])
            
            slider = Slider(
                ax_slider,
                f"{punto['nombre']} (Km {punto['km']})",
                0, 1000,
                valinit=punto['flujo'],
                valstep=10,
                color='skyblue'
            )
            self.sliders.append(slider)
            y_pos -= 0.034
        
        # Botones (debajo de los sliders de control)
        ax_reset = plt.axes([0.12, 0.08, 0.15, 0.04])
        btn_reset = Button(ax_reset, 'Reiniciar', color='lightcoral', hovercolor='coral')
        
        ax_analisis = plt.axes([0.30, 0.08, 0.17, 0.04])
        btn_analisis = Button(ax_analisis, 'Análisis', color='lightgreen', hovercolor='green')
        
        # Slider de nivel temporal (arriba a la derecha)
        ax_nivel = plt.axes([0.60, 0.29, 0.30, 0.018])
        self.slider_nivel = Slider(
            ax_nivel,
            'Nivel Temporal (Hora del día)',
            0, self.niveles - 1,
            valinit=self.nivel_actual,
            valstep=1,
            color='orange'
        )
        
        # Conectar eventos
        for slider in self.sliders:
            slider.on_changed(self.actualizar)
        self.slider_nivel.on_changed(self.actualizar)
        btn_reset.on_clicked(self.reiniciar)
        btn_analisis.on_clicked(self.mostrar_analisis)
        
        # Leyenda de colores (arriba a la derecha, más alta)
        leyenda_text = (
            "════════════════════════════\n"
            "      NIVELES DE FLUJO\n"
            "════════════════════════════\n"
            "🟢 ÓPTIMO: 600-800 veh/h\n"
            "🟡 MODERADO: 400-600 veh/h\n"
            "🟠 BAJO: 200-400 veh/h\n"
            "🔴 CONGESTIÓN: > 800 veh/h\n"
            "⚫ MUY BAJO: < 200 veh/h\n"
            "════════════════════════════"
        )
        plt.figtext(0.60, 0.62, leyenda_text, fontsize=8.5, 
                   family='monospace',
                   bbox=dict(boxstyle='round', facecolor='lightyellow', alpha=0.85))
        
        # Fórmula matemática del modelo (centro izquierda abajo - posición original)
        formula_text = (
            "╔═══════════════════════════════════════════════════════╗\n"
            "║              MODELO MATEMÁTICO DE FLUJO              ║\n"
            "╚═══════════════════════════════════════════════════════╝\n"
            "\n"
            "  Función de Flujo Vehicular:\n"
            "\n"
            "  F(km, c, t) = Σ [Iᵢ × fₜ × fᶜ × e^(-d²/100)] + R\n"
            "\n"
            "  Donde:\n"
            "  • F(km, c, t) = Flujo en kilómetro km, carril c, tiempo t\n"
            "  • Iᵢ = Intensidad del punto de control i (0-1000 veh/h)\n"
            "  • fₜ = Factor temporal: 0.5 + 0.5×sin(t×π/6)\n"
            "  • fᶜ = Factor de carril: 1.0 - |c - 3|×0.15\n"
            "  • d = Distancia al punto de control i\n"
            "  • R = Ruido aleatorio: Uniform(-30, 30)\n"
            "  • e^(-d²/100) = Influencia gaussiana (decaimiento)\n"
            "\n"
            "  Modelo: Interpolación gaussiana multi-punto"
        )
        plt.figtext(0.55, 0.01, formula_text, fontsize=7.5, 
                   family='monospace',
                   bbox=dict(boxstyle='round', facecolor='lightblue', 
                           edgecolor='darkblue', linewidth=2, alpha=0.9))
        
        # Información del equipo (en medio de fórmula e info modelo)
        equipo_text = (
            "╔══════════════════════════════╗\n"
            "║   INFORMACIÓN DEL EQUIPO    ║\n"
            "╚══════════════════════════════╝\n"
            "\n"
            "CARRERA:\n"
            "Ing. Tecnologías de la\n"
            "Información e Innovación\n"
            "Digital\n"
            "\n"
            "INTEGRANTES:\n"
            "• Suarez Alvarado\n"
            "  Ehud Jockzan\n"
            "• Rosales Huesca\n"
            "  David Fernando"
        )
        plt.figtext(0.78, 0.01, equipo_text, fontsize=7, 
                   family='monospace',
                   bbox=dict(boxstyle='round', facecolor='lightyellow', 
                           edgecolor='darkorange', linewidth=2, alpha=0.9))
        
        # Información del modelo (derecha abajo - posición original)
        info_text = (
            f"╔══════════════════════╗\n"
            f"║  INFORMACIÓN MODELO  ║\n"
            f"╚══════════════════════╝\n"
            f"Longitud: {self.longitud} km\n"
            f"Carriles: {self.carriles}\n"
            f"Niveles: {self.niveles}\n"
            f"Puntos: {len(self.puntos_control)}\n"
            f"Flujo máx: {self.flujo_max} veh/h"
        )
        plt.figtext(0.92, 0.01, info_text, fontsize=7.5, 
                   family='monospace',
                   bbox=dict(boxstyle='round', facecolor='lightcyan', alpha=0.85))
        
        plt.show()
    
    def actualizar(self, val):
        """
        Función de actualización optimizada (sin duplicar barras de color)
        """
        # Actualizar parámetros
        for i, slider in enumerate(self.sliders):
            self.puntos_control[i]['flujo'] = slider.val
        
        self.nivel_actual = int(self.slider_nivel.val)
        
        # Regenerar mapa
        self.generar_mapa_flujos()
        
        # Limpiar paneles
        self.ax_2d.clear()
        self.ax_3d.clear()
        
        # Redibujar paneles
        self.dibujar_mapa_2d()
        self.dibujar_mapa_3d_mejorado()
        
        self.fig.canvas.draw_idle()
    
    def reiniciar(self, event):
        """
        Reinicia todos los valores
        """
        for slider in self.sliders:
            slider.reset()
        self.slider_nivel.reset()
    
    def mostrar_analisis(self, event):
        """
        Muestra análisis en hilo separado (no bloquea interfaz)
        """
        thread = threading.Thread(target=self.generar_reporte_detallado)
        thread.daemon = True
        thread.start()
    
    def dibujar_mapa_2d(self):
        """
        Dibuja el mapa de calor 2D con línea de flujo
        """
        datos_nivel = self.mapa_flujos[self.nivel_actual]
        
        # Mapa de calor
        im = self.ax_2d.imshow(datos_nivel, cmap='RdYlGn_r', aspect='auto',
                      interpolation='bilinear', vmin=0, vmax=1000,
                      extent=[0, self.longitud, 0, self.carriles])
        
        # Líneas de carriles
        for carril in range(self.carriles + 1):
            self.ax_2d.axhline(y=carril, color='white', linewidth=2, alpha=0.6)
        
        # Línea de flujo conectando puntos
        kms = [p['km'] for p in self.puntos_control]
        flujos_promedio = []
        
        for km in kms:
            flujo = np.mean(datos_nivel[:, km])
            flujos_promedio.append(flujo / 1000 * self.carriles)
        
        # Línea principal
        self.ax_2d.plot(kms, flujos_promedio, 'b-', linewidth=5, alpha=0.8, 
               label='Línea de Flujo', zorder=10)
        
        # Marcar puntos de control
        for i, punto in enumerate(self.puntos_control):
            km = punto['km']
            flujo = flujos_promedio[i] / self.carriles * 1000
            color, estado = self.obtener_color_flujo(flujo)
            
            # Punto
            self.ax_2d.plot(km, flujos_promedio[i], 'o', markersize=18, 
                   color=color, markeredgecolor='black', 
                   markeredgewidth=3, zorder=20)
            
            # Etiqueta
            self.ax_2d.text(km, flujos_promedio[i] + 0.6, 
                   f"{punto['nombre']}\n{int(flujo)} veh/h\n[{estado}]",
                   ha='center', va='bottom', fontsize=7.5, fontweight='bold',
                   bbox=dict(boxstyle='round,pad=0.4', facecolor=color, 
                           edgecolor='black', linewidth=2, alpha=0.95))
        
        # Configuración
        self.ax_2d.set_xlabel('Kilometraje de la Carretera (km)', fontsize=11, fontweight='bold')
        self.ax_2d.set_ylabel('Carril', fontsize=11, fontweight='bold')
        self.ax_2d.set_title(f'Mapa de Calor 2D - Nivel {self.nivel_actual} (Hora: {self.nivel_actual * 2.4:.1f}h)', 
                    fontsize=12, fontweight='bold', pad=10)
        
        self.ax_2d.set_yticks(np.arange(self.carriles) + 0.5)
        self.ax_2d.set_yticklabels([f'Carril {i+1}' for i in range(self.carriles)])
        self.ax_2d.grid(True, alpha=0.2, linestyle='--', color='white')
        
        # Barra de color (solo si no existe, evitar duplicación)
        if self.cbar_2d is None:
            self.cbar_2d = plt.colorbar(im, ax=self.ax_2d, fraction=0.046, pad=0.04)
            self.cbar_2d.set_label('Flujo Vehicular (veh/hora)', rotation=270, labelpad=18, 
                          fontweight='bold', fontsize=10)
        else:
            self.cbar_2d.update_normal(im)
        
        self.ax_2d.legend(loc='upper left', fontsize=9, framealpha=0.9)
    
    def dibujar_mapa_3d_mejorado(self):
        """
        Dibuja vista 3D MEJORADA con líneas de contorno visibles
        """
        datos_nivel = self.mapa_flujos[self.nivel_actual]
        
        # Crear mallas de coordenadas
        X = self.X.T
        Y = self.Y.T
        Z = datos_nivel.T
        
        # SUPERFICIE 3D con mapa de calor
        surf = self.ax_3d.plot_surface(
            X, Y, Z,
            cmap='RdYlGn_r',
            linewidth=0,
            antialiased=True,
            alpha=0.85,
            vmin=0,
            vmax=1000,
            shade=True
        )
        
        # LÍNEAS DE CONTORNO 3D (proyectadas en diferentes niveles)
        niveles_contorno = [200, 400, 600, 800]
        colores_contorno = ['gray', 'orange', 'yellow', 'red']
        
        for nivel_flujo, color in zip(niveles_contorno, colores_contorno):
            self.ax_3d.contour(X, Y, Z, levels=[nivel_flujo], 
                      colors=color, linewidths=3, 
                      linestyles='solid', alpha=0.8)
        
        # WIREFRAME para mostrar estructura
        self.ax_3d.plot_wireframe(X, Y, Z, color='black', linewidth=0.3, 
                         alpha=0.15, rstride=2, cstride=2)
        
        # Marcar puntos de control en 3D
        for punto in self.puntos_control:
            km = punto['km']
            carril = punto['carril']
            flujo = datos_nivel[carril, km]
            color, estado = self.obtener_color_flujo(flujo)
            
            # Punto marcador
            self.ax_3d.scatter([km], [carril], [flujo], 
                      color=color, s=250, marker='o',
                      edgecolors='black', linewidths=3, 
                      zorder=100, alpha=1.0)
            
            # Línea vertical desde la base
            self.ax_3d.plot([km, km], [carril, carril], [0, flujo],
                   color=color, linewidth=3, linestyle='--', 
                   alpha=0.7, zorder=90)
        
        # Línea de flujo conectando puntos en 3D
        kms_control = [p['km'] for p in self.puntos_control]
        carriles_control = [p['carril'] for p in self.puntos_control]
        flujos_control = [datos_nivel[p['carril'], p['km']] for p in self.puntos_control]
        
        self.ax_3d.plot(kms_control, carriles_control, flujos_control,
               'b-', linewidth=5, alpha=0.9, zorder=95,
               label='Línea de Flujo Principal')
        
        # Configuración de ejes
        self.ax_3d.set_xlabel('Kilómetro', fontsize=10, fontweight='bold', labelpad=8)
        self.ax_3d.set_ylabel('Carril', fontsize=10, fontweight='bold', labelpad=8)
        self.ax_3d.set_zlabel('Flujo Vehicular (veh/h)', fontsize=10, fontweight='bold', labelpad=8)
        self.ax_3d.set_title(f'Vista 3D con Mapa de Calor - Nivel {self.nivel_actual}', 
                    fontsize=12, fontweight='bold', pad=12)
        
        # Límites
        self.ax_3d.set_xlim(0, self.longitud)
        self.ax_3d.set_ylim(0, self.carriles)
        self.ax_3d.set_zlim(0, 1000)
        
        # Ángulo de vista optimizado
        self.ax_3d.view_init(elev=30, azim=225)
        
        # Grid 3D
        self.ax_3d.grid(True, alpha=0.3, linestyle='--')
        
        # Ticks
        self.ax_3d.set_xticks(np.linspace(0, self.longitud, 6))
        self.ax_3d.set_yticks(np.arange(0, self.carriles + 1))
        self.ax_3d.set_zticks(np.linspace(0, 1000, 6))
        
        # Leyenda
        self.ax_3d.legend(loc='upper left', fontsize=8)
        
        # Barra de color para el 3D (solo si no existe)
        if self.cbar_3d is None:
            self.cbar_3d = self.fig.colorbar(surf, ax=self.ax_3d, shrink=0.6, aspect=10, pad=0.12)
            self.cbar_3d.set_label('Flujo (veh/h)', rotation=270, labelpad=15, fontweight='bold')
        else:
            self.cbar_3d.update_normal(surf)
    
    def generar_reporte_detallado(self):
        """
        Genera reporte en consola (no bloquea interfaz)
        """
        datos_nivel = self.mapa_flujos[self.nivel_actual]
        
        print("\n" + "="*70)
        print("  🚗 REPORTE DE FLUJO VEHICULAR 🚗")
        print("="*70)
        
        print(f"\n📍 INFORMACIÓN GENERAL")
        print(f"   Longitud: {self.longitud} km")
        print(f"   Carriles: {self.carriles}")
        print(f"   Nivel: {self.nivel_actual} (Hora: {self.nivel_actual * 2.4:.1f}h)")
        
        print(f"\n📊 ESTADÍSTICAS")
        print(f"   Flujo total: {int(np.sum(datos_nivel)):,} veh/h")
        print(f"   Promedio: {int(np.mean(datos_nivel))} veh/h")
        print(f"   Máximo: {int(np.max(datos_nivel))} veh/h")
        print(f"   Mínimo: {int(np.min(datos_nivel))} veh/h")
        
        print(f"\n🎯 PUNTOS DE CONTROL")
        for i, punto in enumerate(self.puntos_control, 1):
            km = punto['km']
            flujo = np.mean(datos_nivel[:, km])
            _, estado = self.obtener_color_flujo(flujo)
            print(f"   {i}. {punto['nombre']} (Km {km}): {int(flujo)} veh/h [{estado}]")
        
        print(f"\n⚠️  ZONAS CRÍTICAS")
        criticas = 0
        for km in range(self.longitud):
            flujo_km = np.mean(datos_nivel[:, km])
            if flujo_km > self.FLUJO_OPTIMO + 200:
                print(f"   ⚠️  Km {km}: CONGESTIÓN ({int(flujo_km)} veh/h)")
                criticas += 1
        
        if criticas == 0:
            print(f"   ✓ No hay zonas con congestión severa")
        
        print("\n" + "="*70 + "\n")


def main():
    """
    Función principal
    """
    print("\n" + "🚗"*35)
    print("  SIMULADOR DE FLUJO VEHICULAR EN CARRETERA 3D")
    print("🚗"*35 + "\n")
    
    print("⏳ Inicializando simulador...")
    simulador = SimuladorFlujosCarretera(longitud=100, carriles=6, niveles=10)
    
    print("✓ Simulador listo")
    print("\n💡 INSTRUCCIONES:")
    print("   - Ajusta sliders para cambiar flujos (0-1000 veh/hora)")
    print("   - Mapa 2D: Vista superior con línea de flujo")
    print("   - Mapa 3D: Vista tridimensional con líneas de contorno")
    print("   - Botón 'Análisis': Reporte en consola (no bloquea)")
    print("\n🚀 Abriendo interfaz...\n")
    
    simulador.visualizar_interactivo()


if __name__ == "__main__":
    main()