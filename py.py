import customtkinter as ctk
from tkintermapview import TkinterMapView
import sqlite3
from datetime import datetime
from tkinter import messagebox

# Banco de Dados Relacional - Conforme sua metodologia de ADS
def conectar_bd():
    conn = sqlite3.connect('earthguard_pro_v3.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS monitoramento (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipo_residuo TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            data_registro TEXT NOT NULL
        )
    ''')
    conn.commit()
    return conn

class EarthGuardApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("EarthGuard Pro - Monitoramento Shangrilá (PR)")
        self.geometry("1100x750")
        self.conn = conectar_bd()
        
        # Variável para controlar o marcador temporário de clique
        self.marker_temp = None

        # Sistema de Abas para Relatórios e Mapeamento
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(padx=20, pady=20, fill="both", expand=True)
        
        self.tab_mapa = self.tabview.add("Mapeamento")
        self.tab_lista = self.tabview.add("Relatórios Gerenciais")

        self.setup_aba_mapa()
        self.setup_aba_lista()

    def setup_aba_mapa(self):
        self.tab_mapa.grid_columnconfigure(1, weight=1)
        self.tab_mapa.grid_rowconfigure(0, weight=1)

        # Barra Lateral - Inputs Limpos (Sem instruções de botão direito)
        self.sidebar = ctk.CTkFrame(self.tab_mapa, width=300)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        
        ctk.CTkLabel(self.sidebar, text="Registrar Poluição", font=("Arial", 20, "bold")).pack(pady=30)
        
        self.entry_tipo = ctk.CTkEntry(self.sidebar, placeholder_text="O que foi encontrado? (ex: Plástico)")
        self.entry_tipo.pack(pady=10, padx=20, fill="x")

        self.entry_lat = ctk.CTkEntry(self.sidebar, placeholder_text="Latitude", state="normal")
        self.entry_lat.pack(pady=10, padx=20, fill="x")

        self.entry_long = ctk.CTkEntry(self.sidebar, placeholder_text="Longitude", state="normal")
        self.entry_long.pack(pady=10, padx=20, fill="x")

        ctk.CTkButton(self.sidebar, text="Confirmar Registro", command=self.salvar_ponto, fg_color="#2E8B57", font=("Arial", 14, "bold")).pack(pady=30, padx=20, fill="x")

        # Mapa Interativo - Centralizado em Shangrilá (PR)
        self.map_widget = TkinterMapView(self.tab_mapa, corner_radius=10)
        self.map_widget.grid(row=0, column=1, sticky="nsew")
        self.map_widget.set_position(-25.6272, -48.4208) # Coordenadas de Shangrilá
        self.map_widget.set_zoom(15)
        
        # Evento de clique direto para preenchimento e marcação visual
        self.map_widget.add_left_click_map_command(self.capturar_clique)
        
        self.carregar_marcadores_salvos()

    def setup_aba_lista(self):
        self.scrollable_frame = ctk.CTkScrollableFrame(self.tab_lista, label_text="Histórico de Registros em Pontal do Paraná (PR)")
        self.scrollable_frame.pack(padx=20, pady=20, fill="both", expand=True)
        self.atualizar_lista()

    def capturar_clique(self, coords):
        # Remove marcador temporário anterior se existir
        if self.marker_temp:
            self.marker_temp.delete()
            
        # Cria novo marcador visual para indicar onde o usuário clicou
        self.marker_temp = self.map_widget.set_marker(coords[0], coords[1], text="Local Selecionado", marker_color_circle="yellow")
        
        # Atualiza campos de texto automaticamente
        self.entry_lat.delete(0, "end")
        self.entry_lat.insert(0, str(round(coords[0], 6)))
        self.entry_long.delete(0, "end")
        self.entry_long.insert(0, str(round(coords[1], 6)))

    def salvar_ponto(self):
        tipo = self.entry_tipo.get()
        try:
            lat = float(self.entry_lat.get())
            lng = float(self.entry_long.get())
            data = datetime.now().strftime("%d/%m/%Y %H:%M")

            if tipo:
                cursor = self.conn.cursor()
                cursor.execute("INSERT INTO monitoramento (tipo_residuo, latitude, longitude, data_registro) VALUES (?, ?, ?, ?)",
                               (tipo, lat, lng, data))
                self.conn.commit()
                
                # Transforma o marcador temporário em fixo (verde)
                self.map_widget.set_marker(lat, lng, text=f"{tipo}", marker_color_circle="#2E8B57")
                if self.marker_temp:
                    self.marker_temp.delete()
                
                self.atualizar_lista()
                messagebox.showinfo("Sucesso", f"O resíduo '{tipo}' foi mapeado com sucesso!")
                self.entry_tipo.delete(0, "end")
            else:
                messagebox.showwarning("Atenção", "Por favor, informe o tipo de resíduo.")
        except ValueError:
            messagebox.showerror("Erro", "Clique no mapa para selecionar o local.")

    def atualizar_lista(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
            
        cursor = self.conn.cursor()
        cursor.execute("SELECT tipo_residuo, data_registro, latitude, longitude FROM monitoramento ORDER BY id DESC")
        for res in cursor.fetchall():
            texto = f"Resíduo: {res[0]} | Data: {res[1]} | Local: {res[2]}, {res[3]}"
            ctk.CTkLabel(self.scrollable_frame, text=texto, anchor="w", justify="left", font=("Arial", 12)).pack(pady=8, padx=10, fill="x")

    def carregar_marcadores_salvos(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT latitude, longitude, tipo_residuo FROM monitoramento")
        for row in cursor.fetchall():
            self.map_widget.set_marker(row[0], row[1], text=row[2], marker_color_circle="#2E8B57")

if __name__ == "__main__":
    app = EarthGuardApp()
    app.mainloop()