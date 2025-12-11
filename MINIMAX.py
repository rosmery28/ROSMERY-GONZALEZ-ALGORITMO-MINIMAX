import pygame
import sys
import time
import copy
import math

# --- CONFIGURACIÓN INICIAL ---
pygame.init()

# Dimensiones adaptadas para mostrar el árbol cómodamente
ANCHO, ALTO = 1100, 680
TAMAÑO_TABLERO = 300
TAMAÑO_CELDA = TAMAÑO_TABLERO // 3
MARGEN = 40

# Colores (Estilo académico/limpio)
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
GRIS_FONDO = (240, 240, 245)
GRIS_LINEA = (200, 200, 200)
AZUL_IA = (0, 102, 204)      # Color para MAX (IA)
ROJO_HUMANO = (204, 0, 0)    # Color para MIN (Humano)
VERDE_EXITO = (0, 153, 76)

pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Proyecto IA: Agente Minimax - UNEG")

# Fuentes
fuente_titulo = pygame.font.SysFont('Arial', 26, bold=True)
fuente_texto = pygame.font.SysFont('Arial', 18)
fuente_mini = pygame.font.SysFont('Arial', 12, bold=True)
fuente_grande = pygame.font.SysFont('Arial', 36, bold=True)

class AgenteMinimax:
    def __init__(self):
        self.reiniciar()
    
    def reiniciar(self):
        self.tablero = [[' ' for _ in range(3)] for _ in range(3)]
        self.jugador_actual = 'X'  # El humano comienza (según costumbre, o se puede cambiar)
        self.juego_terminado = False
        self.ganador = None
        self.arbol_visualizacion = [] # Datos para pintar el grafo
        self.mensaje_estado = "Tu turno (Juegas con X)"

    def obtener_celdas_vacias(self):
        return [(i, j) for i in range(3) for j in range(3) if self.tablero[i][j] == ' ']

    def verificar_ganador(self, jugador):
        # Verificar filas, columnas y diagonales
        t = self.tablero
        # Filas y Columnas
        for i in range(3):
            if all(t[i][j] == jugador for j in range(3)): return True
            if all(t[j][i] == jugador for j in range(3)): return True
        # Diagonales
        if all(t[i][i] == jugador for i in range(3)): return True
        if all(t[i][2-i] == jugador for i in range(3)): return True
        return False

    def tablero_lleno(self):
        return all(self.tablero[i][j] != ' ' for i in range(3) for j in range(3))

    def realizar_movimiento(self, fila, col):
        if self.tablero[fila][col] == ' ' and not self.juego_terminado:
            self.tablero[fila][col] = self.jugador_actual
            
            # Verificar estado terminal
            if self.verificar_ganador(self.jugador_actual):
                self.juego_terminado = True
                self.ganador = self.jugador_actual
                self.mensaje_estado = f"¡Ganador: {'IA (O)' if self.ganador == 'O' else 'Humano (X)'}!"
            elif self.tablero_lleno():
                self.juego_terminado = True
                self.mensaje_estado = "¡Empate! (Estado Terminal)"
            else:
                # Cambiar turno
                self.jugador_actual = 'O' if self.jugador_actual == 'X' else 'X'
                self.mensaje_estado = f"Turno de: {'IA (O)' if self.jugador_actual == 'O' else 'Humano (X)'}"
                
                # Si es turno de la IA, ejecutar lógica
                if self.jugador_actual == 'O' and not self.juego_terminado:
                    self.ejecutar_turno_ia()

    # --- LÓGICA MINIMAX (CORE DEL PROYECTO) ---
    def ejecutar_turno_ia(self):
        # Renderizamos un momento para que se vea que "piensa"
        pygame.display.flip()
        time.sleep(0.5) 
        
        mejor_puntaje = -math.inf
        mejor_movimiento = None
        self.arbol_visualizacion = [] # Limpiamos el árbol anterior

        # Nivel 1: Explorar movimientos posibles (Raíz del sub-árbol)
        celdas = self.obtener_celdas_vacias()
        
        for (i, j) in celdas:
            self.tablero[i][j] = 'O' # Simular movimiento IA
            
            # Llamada recursiva
            puntaje = self.minimax(self.tablero, 0, False)
            
            # Guardar datos para el Gráfico (Requerimiento del PDF)
            # Normalizamos el puntaje para mostrar +1, 0, -1 como pide el paper
            utilidad_visual = 0
            if puntaje > 0: utilidad_visual = 1
            elif puntaje < 0: utilidad_visual = -1
            
            self.arbol_visualizacion.append({
                'tablero': copy.deepcopy(self.tablero),
                'utilidad': utilidad_visual,
                'raw_score': puntaje,
                'mov': (i, j)
            })

            self.tablero[i][j] = ' ' # Backtracking (Deshacer)

            if puntaje > mejor_puntaje:
                mejor_puntaje = puntaje
                mejor_movimiento = (i, j)
        
        if mejor_movimiento:
            self.realizar_movimiento(mejor_movimiento[0], mejor_movimiento[1])

    def minimax(self, tablero, profundidad, es_maximizando):
        # Evaluación de estados terminales
        if self.verificar_ganador('O'): return 10 - profundidad
        if self.verificar_ganador('X'): return profundidad - 10
        if self.tablero_lleno(): return 0

        if es_maximizando: # Turno MAX (IA)
            max_eval = -math.inf
            for (i, j) in self.obtener_celdas_vacias():
                tablero[i][j] = 'O'
                eval = self.minimax(tablero, profundidad + 1, False)
                tablero[i][j] = ' '
                max_eval = max(max_eval, eval)
            return max_eval
        else: # Turno MIN (Humano)
            min_eval = math.inf
            for (i, j) in self.obtener_celdas_vacias():
                tablero[i][j] = 'X'
                eval = self.minimax(tablero, profundidad + 1, True)
                tablero[i][j] = ' '
                min_eval = min(min_eval, eval)
            return min_eval

# --- INTERFAZ GRÁFICA (GUI) ---

def dibujar_tablero_principal(juego):
    # Dibuja el tablero jugable a la izquierda
    base_x = MARGEN
    base_y = MARGEN + 80
    
    # Etiqueta MAX/MIN según turno
    if juego.jugador_actual == 'O':
        etiqueta = "Turno: MAX (IA)"
        color = AZUL_IA
    else:
        etiqueta = "Turno: MIN (Humano)"
        color = ROJO_HUMANO
        
    pygame.draw.rect(pantalla, BLANCO, (base_x, base_y, TAMAÑO_TABLERO, TAMAÑO_TABLERO))
    pygame.draw.rect(pantalla, NEGRO, (base_x, base_y, TAMAÑO_TABLERO, TAMAÑO_TABLERO), 3)
    
    # Líneas
    for i in range(1, 3):
        # Horizontales
        pygame.draw.line(pantalla, NEGRO, (base_x, base_y + i * TAMAÑO_CELDA), (base_x + TAMAÑO_TABLERO, base_y + i * TAMAÑO_CELDA), 2)
        # Verticales
        pygame.draw.line(pantalla, NEGRO, (base_x + i * TAMAÑO_CELDA, base_y), (base_x + i * TAMAÑO_CELDA, base_y + TAMAÑO_TABLERO), 2)

    # Fichas
    for i in range(3):
        for j in range(3):
            cx = base_x + j * TAMAÑO_CELDA + TAMAÑO_CELDA // 2
            cy = base_y + i * TAMAÑO_CELDA + TAMAÑO_CELDA // 2
            ficha = juego.tablero[i][j]
            if ficha == 'X':
                dibujar_x(cx, cy, TAMAÑO_CELDA//2 - 15, ROJO_HUMANO)
            elif ficha == 'O':
                pygame.draw.circle(pantalla, AZUL_IA, (cx, cy), TAMAÑO_CELDA//2 - 15, 4)
    
    # Mostrar mensaje superior
    texto = fuente_titulo.render(etiqueta, True, color)
    pantalla.blit(texto, (base_x, base_y - 40))

def dibujar_x(x, y, radio, color):
    pygame.draw.line(pantalla, color, (x - radio, y - radio), (x + radio, y + radio), 5)
    pygame.draw.line(pantalla, color, (x + radio, y - radio), (x - radio, y + radio), 5)

def dibujar_mini_tablero(x, y, tablero, utilidad):
    size = 60
    cell = size // 3
    
    # Fondo blanco y borde
    pygame.draw.rect(pantalla, BLANCO, (x, y, size, size))
    border_color = NEGRO
    # Colorear borde según utilidad (Verde si gana IA, Rojo si pierde)
    if utilidad == 1: border_color = VERDE_EXITO
    elif utilidad == -1: border_color = ROJO_HUMANO
    
    pygame.draw.rect(pantalla, border_color, (x, y, size, size), 2)
    
    # Rejilla simple
    for k in range(1, 3):
        pygame.draw.line(pantalla, GRIS_LINEA, (x, y + k*cell), (x+size, y + k*cell))
        pygame.draw.line(pantalla, GRIS_LINEA, (x + k*cell, y), (x + k*cell, y+size))
    
    # Fichas diminutas
    for i in range(3):
        for j in range(3):
            if tablero[i][j] != ' ':
                cx = x + j*cell + cell//2
                cy = y + i*cell + cell//2
                color = ROJO_HUMANO if tablero[i][j] == 'X' else AZUL_IA
                if tablero[i][j] == 'O':
                    pygame.draw.circle(pantalla, color, (cx, cy), 5, 1)
                else:
                    l = 4
                    pygame.draw.line(pantalla, color, (cx-l, cy-l), (cx+l, cy+l), 2)
                    pygame.draw.line(pantalla, color, (cx+l, cy-l), (cx-l, cy+l), 2)

    # Texto de utilidad (+1, 0, -1) como en el PDF
    txt_util = fuente_mini.render(f"U: {utilidad:+d}", True, border_color)
    pantalla.blit(txt_util, (x + 10, y + size + 5))

def dibujar_grafo_decisiones(juego):
    # Área derecha de la pantalla
    area_x = TAMAÑO_TABLERO + MARGEN * 2
    area_y = MARGEN + 50
    ancho_area = ANCHO - area_x - MARGEN
    
    # Título del Grafo
    titulo = fuente_titulo.render("Grafo de Decisiones (Minimax)", True, NEGRO)
    pantalla.blit(titulo, (area_x, MARGEN))
    
    # Niveles (Labels MAX/MIN como en el PDF)
    lbl_max = fuente_texto.render("Nivel: MAX (IA)", True, AZUL_IA)
    pantalla.blit(lbl_max, (area_x + ancho_area//2 - 50, area_y))
    
    # Nodo Raíz (Estado actual o previo a la decisión)
    root_x = area_x + ancho_area // 2 - 30
    root_y = area_y + 30
    
    # Dibujamos un nodo representativo del estado "padre"
    pygame.draw.circle(pantalla, AZUL_IA, (root_x + 30, root_y + 30), 5)
    
    # Dibujamos las ramas
    nodos = juego.arbol_visualizacion
    cant = len(nodos)
    
    if cant > 0:
        espacio = ancho_area // cant
        start_x = area_x + (ancho_area - (cant * 70)) // 2 
        
        lbl_term = fuente_texto.render("Posibles Futuros (Evaluados)", True, NEGRO)
        pantalla.blit(lbl_term, (area_x, root_y + 80))

        for idx, nodo in enumerate(nodos):
            child_x = start_x + idx * 80
            child_y = root_y + 120
            
            # Línea conectora (Estilo árbol)
            pygame.draw.line(pantalla, NEGRO, (root_x + 30, root_y + 30), (child_x + 30, child_y), 1)
            
            # Dibujar el mini tablero
            dibujar_mini_tablero(child_x, child_y, nodo['tablero'], nodo['utilidad'])
            
            # Si este fue el movimiento elegido, resaltarlo
            if nodo['raw_score'] == max(n['raw_score'] for n in nodos):
                pygame.draw.rect(pantalla, VERDE_EXITO, (child_x-2, child_y-2, 64, 64), 2)
                txt_choice = fuente_mini.render("ELEGIDO", True, VERDE_EXITO)
                pantalla.blit(txt_choice, (child_x, child_y - 15))

def main():
    juego = AgenteMinimax()
    reloj = pygame.time.Clock()
    
    # Botón Reiniciar
    btn_rect = pygame.Rect(ANCHO - 200, ALTO - 60, 150, 40)
    
    corriendo = True
    while corriendo:
        pantalla.fill(GRIS_FONDO)
        
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                corriendo = False
            
            if evento.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                
                # Clic en Tablero Principal
                bx, by = MARGEN, MARGEN + 80
                if bx < mx < bx + TAMAÑO_TABLERO and by < my < by + TAMAÑO_TABLERO:
                    if juego.jugador_actual == 'X':
                        col = (mx - bx) // TAMAÑO_CELDA
                        fil = (my - by) // TAMAÑO_CELDA
                        juego.realizar_movimiento(fil, col)
                
                # Clic en Reiniciar
                if btn_rect.collidepoint(mx, my):
                    juego.reiniciar()

        # --- DIBUJADO DE ELEMENTOS ---
        
        # 1. Cabecera UNEG
        texto_uni = fuente_mini.render("UNEG - Ing. Informática - Prof. Manuel Paniccia", True, (100, 100, 100))
        pantalla.blit(texto_uni, (MARGEN, 10))
        
        # 2. Tablero Juego
        dibujar_tablero_principal(juego)
        
        # 3. Mensaje de Estado
        msg = fuente_titulo.render(juego.mensaje_estado, True, NEGRO)
        pantalla.blit(msg, (MARGEN, ALTO - 80))
        
        # 4. Grafo de Decisiones (Requerimiento Clave)
        if not juego.juego_terminado and juego.arbol_visualizacion:
            dibujar_grafo_decisiones(juego)
        elif juego.juego_terminado:
            # Mantener el último árbol visible o mostrar mensaje
            if juego.arbol_visualizacion: dibujar_grafo_decisiones(juego)

        # 5. Botón
        pygame.draw.rect(pantalla, AZUL_IA, btn_rect, border_radius=5)
        txt_btn = fuente_texto.render("Nuevo Juego", True, BLANCO)
        pantalla.blit(txt_btn, (btn_rect.x + 10, btn_rect.y + 10))
        
        pygame.display.flip()
        reloj.tick(30)
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()