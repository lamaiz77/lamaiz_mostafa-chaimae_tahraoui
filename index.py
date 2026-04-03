import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import csv
import os
from datetime import datetime

# fichier CSV
FILE = "produits.csv"
FILE_VENTES = "ventes.csv"

if not os.path.exists(FILE):
    with open(FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["ID", "Nom", "Prix", "Quantite", "Categorie"])

if not os.path.exists(FILE_VENTES):
    with open(FILE_VENTES, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Date", "Produit", "Quantite", "Total", "Client"])

def get_new_id():
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)
            ids = [int(row[0]) for row in reader if row]
            return max(ids) + 1 if ids else 1
    except:
        return 1

def ajouter_produit():
    nom = entry_nom.get()
    prix = entry_prix.get()
    quantite = entry_quantite.get()
    categorie = entry_categorie.get()

    if nom == "" or prix == "" or quantite == "":
        messagebox.showwarning("Erreur", "Remplir tous les champs")
        return

    try:
        prix = float(prix)
        quantite = int(quantite)
        if prix <= 0 or quantite < 0:
            raise ValueError
    except:
        messagebox.showerror("Erreur", "Prix doit être nombre positif, Quantité nombre entier")
        return

    new_id = get_new_id()

    with open(FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([new_id, nom, prix, quantite, categorie])

    messagebox.showinfo("Succès", f"Produit '{nom}' ajouté avec ID: {new_id}")
    vider_champs()
    afficher_produits()

# afficher produits dans Treeview
def afficher_produits():
    for item in tree.get_children():
        tree.delete(item)
    
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)  # sauter l'en-tête
            for row in reader:
                if len(row) >= 4:
                    tree.insert("", tk.END, values=(row[0], row[1], f"{float(row[2]):.2f}", row[3], row[4] if len(row) > 4 else ""))
    except Exception as e:
        messagebox.showerror("Erreur", f"Erreur de lecture: {e}")

def rechercher_produit():
    mot_cle = entry_recherche.get().lower()
    if not mot_cle:
        afficher_produits()
        return
    
    for item in tree.get_children():
        tree.delete(item)
    
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if len(row) >= 2 and (mot_cle in row[1].lower() or mot_cle in row[4].lower() if len(row) > 4 else False):
                    tree.insert("", tk.END, values=(row[0], row[1], f"{float(row[2]):.2f}", row[3], row[4] if len(row) > 4 else ""))
    except Exception as e:
        messagebox.showerror("Erreur", f"Erreur de recherche: {e}")

def supprimer_produit():
    selection = tree.selection()
    if not selection:
        messagebox.showwarning("Attention", "Sélectionnez un produit à supprimer")
        return
    
    item = tree.item(selection[0])
    values = item['values']
    
    if not values or len(values) < 2:
        messagebox.showerror("Erreur", "Impossible de récupérer les données du produit")
        return
        
    id_produit = values[0]
    nom_produit = values[1]
    
    if messagebox.askyesno("Confirmation", f"Supprimer '{nom_produit}' ?"):
        lignes = []
        with open(FILE, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            lignes = list(reader)
        
        with open(FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(lignes[0])  # en-tête
            for row in lignes[1:]:
                if row[0] != id_produit:
                    writer.writerow(row)
        
        messagebox.showinfo("Succès", "Produit supprimé")
        afficher_produits()

def modifier_produit():
    selection = tree.selection()
    if not selection:
        messagebox.showwarning("Attention", "Sélectionnez un produit à modifier")
        return
    
    item = tree.item(selection[0])
    values = item['values']
    
    if not values or len(values) < 4:
        messagebox.showerror("Erreur", "Impossible de récupérer les données du produit")
        return
        
    id_produit = values[0]
    
    mod_window = tk.Toplevel(root)
    mod_window.title("Modifier produit")
    mod_window.geometry("300x250")
    mod_window.configure(bg='white')
    
    tk.Label(mod_window, text="Nom:", bg='white').grid(row=0, column=0, pady=5, padx=5)
    entry_mod_nom = tk.Entry(mod_window)
    entry_mod_nom.insert(0, values[1])
    entry_mod_nom.grid(row=0, column=1, pady=5)
    
    tk.Label(mod_window, text="Prix:", bg='white').grid(row=1, column=0, pady=5, padx=5)
    entry_mod_prix = tk.Entry(mod_window)
    # Enlever le DH du prix s'il y est
    prix_value = values[2].replace(" DH", "") if "DH" in str(values[2]) else values[2]
    entry_mod_prix.insert(0, prix_value)
    entry_mod_prix.grid(row=1, column=1, pady=5)
    
    tk.Label(mod_window, text="Quantité:", bg='white').grid(row=2, column=0, pady=5, padx=5)
    entry_mod_quantite = tk.Entry(mod_window)
    entry_mod_quantite.insert(0, values[3])
    entry_mod_quantite.grid(row=2, column=1, pady=5)
    
    tk.Label(mod_window, text="Catégorie:", bg='white').grid(row=3, column=0, pady=5, padx=5)
    entry_mod_categorie = tk.Entry(mod_window)
    entry_mod_categorie.insert(0, values[4] if len(values) > 4 else "")
    entry_mod_categorie.grid(row=3, column=1, pady=5)
    
    def sauvegarder_modif():
        try:
            new_nom = entry_mod_nom.get()
            new_prix = float(entry_mod_prix.get())
            new_quantite = int(entry_mod_quantite.get())
            new_categorie = entry_mod_categorie.get()
            
            if new_nom == "":
                messagebox.showerror("Erreur", "Le nom ne peut pas être vide")
                return
                
            if new_prix <= 0 or new_quantite < 0:
                raise ValueError
            
            lignes = []
            with open(FILE, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                lignes = list(reader)
            
            with open(FILE, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(lignes[0])  # en-tête
                for row in lignes[1:]:
                    if row[0] == id_produit:
                        writer.writerow([id_produit, new_nom, new_prix, new_quantite, new_categorie])
                    else:
                        writer.writerow(row)
            
            messagebox.showinfo("Succès", "Produit modifié")
            mod_window.destroy()
            afficher_produits()
            
        except ValueError:
            messagebox.showerror("Erreur", "Prix doit être un nombre positif et Quantité un nombre entier positif!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur: {e}")
    
    tk.Button(mod_window, text="Enregistrer", command=sauvegarder_modif, 
              bg='#27ae60', fg='white').grid(row=4, column=0, columnspan=2, pady=10)

def passer_commande():
    selection = tree.selection()
    if not selection:
        messagebox.showwarning("Attention", "Sélectionnez un produit à vendre")
        return
    
    item = tree.item(selection[0])
    values = item['values']
    
    if not values or len(values) < 4:
        messagebox.showerror("Erreur", "Impossible de récupérer les données du produit")
        return
        
    id_produit = values[0]
    nom_produit = values[1]
    
    prix_str = values[2].replace(" DH", "") if "DH" in str(values[2]) else values[2]
    prix = float(prix_str)
    quantite_dispo = int(values[3])
    
    if quantite_dispo <= 0:
        messagebox.showwarning("Stock insuffisant", "Ce produit n'est pas disponible en stock!")
        return
    
    cmd_window = tk.Toplevel(root)
    cmd_window.title("Passer commande")
    cmd_window.geometry("350x300")
    cmd_window.configure(bg='white')
    
    tk.Label(cmd_window, text=f"Produit: {nom_produit}", font=('Arial', 12, 'bold'), bg='white').pack(pady=5)
    tk.Label(cmd_window, text=f"Prix unitaire: {prix:.2f} DH", bg='white').pack(pady=5)
    tk.Label(cmd_window, text=f"Stock disponible: {quantite_dispo}", bg='white').pack(pady=5)
    
    tk.Label(cmd_window, text="Quantité à acheter:", bg='white').pack(pady=5)
    spin_quantite = tk.Spinbox(cmd_window, from_=1, to=quantite_dispo, width=15)
    spin_quantite.pack(pady=5)
    
    tk.Label(cmd_window, text="Nom du client:", bg='white').pack(pady=5)
    entry_client = tk.Entry(cmd_window, width=30)
    entry_client.pack(pady=5)
    
    def valider_commande():
        try:
            quantite = int(spin_quantite.get())
            client = entry_client.get().strip()
            
            if quantite <= 0 or quantite > quantite_dispo:
                messagebox.showerror("Erreur", "Quantité invalide!")
                return
            
            if client == "":
                client = "Anonyme"
            
            total = quantite * prix
            
            lignes = []
            with open(FILE, "r", encoding="utf-8") as f:
                reader = csv.reader(f)
                lignes = list(reader)
            
            with open(FILE, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(lignes[0])  # en-tête
                for row in lignes[1:]:
                    if row[0] == id_produit:
                        new_quantite = int(row[3]) - quantite
                        writer.writerow([row[0], row[1], row[2], new_quantite, row[4] if len(row) > 4 else ""])
                    else:
                        writer.writerow(row)
            
            date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(FILE_VENTES, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([date, nom_produit, quantite, f"{total:.2f}", client])
            
            messagebox.showinfo("Succès", 
                              f"Commande validée!\n\n"
                              f"Produit: {nom_produit}\n"
                              f"Quantité: {quantite}\n"
                              f"Total: {total:.2f} DH\n"
                              f"Client: {client}")
            
            cmd_window.destroy()
            afficher_produits()
            
        except ValueError:
            messagebox.showerror("Erreur", "Veuillez entrer une quantité valide!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur: {e}")
    
    tk.Button(cmd_window, text="Valider commande", command=valider_commande,
              bg='#3498db', fg='white', font=('Arial', 12)).pack(pady=10)

# afficher statistiques
def afficher_statistiques():
    stats_window = tk.Toplevel(root)
    stats_window.title("Statistiques")
    stats_window.geometry("500x400")
    stats_window.configure(bg='white')
    
    total_produits = 0
    valeur_stock = 0
    produits_rupture = []
    
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader)
            for row in reader:
                if len(row) >= 4:
                    quantite = int(row[3])
                    prix = float(row[2])
                    total_produits += quantite
                    valeur_stock += quantite * prix
                    if quantite == 0:
                        produits_rupture.append(row[1])
    except:
        pass
    
    total_ventes = 0
    nombre_ventes = 0
    try:
        with open(FILE_VENTES, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader, None)
            for row in reader:
                if len(row) >= 4:
                    nombre_ventes += 1
                    total_ventes += float(row[3])
    except:
        pass
    
    tk.Label(stats_window, text="📊 STATISTIQUES", font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
    
    stats_text = f"""
    📦 Produits en stock: {total_produits} unités
    💰 Valeur du stock: {valeur_stock:.2f} DH
    🛒 Nombre de ventes: {nombre_ventes}
    💵 Chiffre d'affaires: {total_ventes:.2f} DH
    
    ⚠️ Produits en rupture de stock:
    """
    
    if produits_rupture:
        for p in produits_rupture:
            stats_text += f"\n   • {p}"
    else:
        stats_text += "\n   Aucun produit en rupture"
    
    tk.Label(stats_window, text=stats_text, font=('Arial', 11), justify=tk.LEFT, bg='white').pack(pady=10, padx=20)
    
    tk.Button(stats_window, text="Fermer", command=stats_window.destroy,
              bg='#95a5a6', fg='white').pack(pady=10)

def afficher_ventes():
    ventes_window = tk.Toplevel(root)
    ventes_window.title("Historique des ventes")
    ventes_window.geometry("700x400")
    ventes_window.configure(bg='#ecf0f1')
    
    tree_ventes = ttk.Treeview(ventes_window, columns=("Date", "Produit", "Quantite", "Total", "Client"), show="headings")
    tree_ventes.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    tree_ventes.heading("Date", text="Date")
    tree_ventes.heading("Produit", text="Produit")
    tree_ventes.heading("Quantite", text="Quantité")
    tree_ventes.heading("Total", text="Total (DH)")
    tree_ventes.heading("Client", text="Client")
    
    tree_ventes.column("Date", width=150)
    tree_ventes.column("Produit", width=150)
    tree_ventes.column("Quantite", width=80)
    tree_ventes.column("Total", width=100)
    tree_ventes.column("Client", width=150)
    
    try:
        with open(FILE_VENTES, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader, None)
            for row in reader:
                if len(row) >= 5:
                    tree_ventes.insert("", tk.END, values=row)
    except Exception as e:
        messagebox.showerror("Erreur", f"Erreur de lecture des ventes: {e}")

def vider_champs():
    entry_nom.delete(0, tk.END)
    entry_prix.delete(0, tk.END)
    entry_quantite.delete(0, tk.END)
    entry_categorie.delete(0, tk.END)
    messagebox.showinfo("Info", "Champs vidés avec succès")

root = tk.Tk()
root.title("Market Online - Gestion de vente")
root.geometry("900x600")

root.configure(bg='#ecf0f1')

menubar = tk.Menu(root)
root.config(menu=menubar)

file_menu = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(label="Fichier", menu=file_menu)
file_menu.add_command(label="Actualiser", command=afficher_produits)
file_menu.add_separator()
file_menu.add_command(label="Quitter", command=root.quit)

stats_menu = tk.Menu(menubar, tearoff=0)
menubar.add_cascade(label="Statistiques", menu=stats_menu)
stats_menu.add_command(label="Voir statistiques", command=afficher_statistiques)
stats_menu.add_command(label="Historique ventes", command=afficher_ventes)

main_frame = tk.Frame(root, bg='#ecf0f1')
main_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

frame_ajout = tk.LabelFrame(main_frame, text="➕ Ajouter un produit", font=('Arial', 12, 'bold'), bg='white')
frame_ajout.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

tk.Label(frame_ajout, text="Nom:", bg='white').grid(row=0, column=0, pady=2, padx=5, sticky="w")
entry_nom = tk.Entry(frame_ajout, width=20)
entry_nom.grid(row=0, column=1, pady=2, padx=5)

tk.Label(frame_ajout, text="Prix:", bg='white').grid(row=1, column=0, pady=2, padx=5, sticky="w")
entry_prix = tk.Entry(frame_ajout, width=20)
entry_prix.grid(row=1, column=1, pady=2, padx=5)

tk.Label(frame_ajout, text="Quantité:", bg='white').grid(row=2, column=0, pady=2, padx=5, sticky="w")
entry_quantite = tk.Entry(frame_ajout, width=20)
entry_quantite.grid(row=2, column=1, pady=2, padx=5)

tk.Label(frame_ajout, text="Catégorie:", bg='white').grid(row=3, column=0, pady=2, padx=5, sticky="w")
entry_categorie = tk.Entry(frame_ajout, width=20)
entry_categorie.grid(row=3, column=1, pady=2, padx=5)

btn_ajouter = tk.Button(frame_ajout, text="Ajouter", command=ajouter_produit, bg='#27ae60', fg='white')
btn_ajouter.grid(row=4, column=0, columnspan=2, pady=5)

frame_recherche = tk.LabelFrame(main_frame, text="🔍 Rechercher", font=('Arial', 12, 'bold'), bg='white')
frame_recherche.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")

entry_recherche = tk.Entry(frame_recherche, width=20)
entry_recherche.grid(row=0, column=0, padx=5, pady=5)
btn_rechercher = tk.Button(frame_recherche, text="Rechercher", command=rechercher_produit, bg='#3498db', fg='white')
btn_rechercher.grid(row=0, column=1, padx=5, pady=5)

frame_boutons = tk.LabelFrame(main_frame, text="⚡ Actions", font=('Arial', 12, 'bold'), bg='white')
frame_boutons.grid(row=2, column=0, padx=5, pady=5, sticky="nsew")

btn_afficher = tk.Button(frame_boutons, text="Afficher tous", command=afficher_produits, bg='#95a5a6', fg='white')
btn_afficher.pack(pady=2, padx=5, fill=tk.X)

btn_modifier = tk.Button(frame_boutons, text="Modifier", command=modifier_produit, bg='#f39c12', fg='white')
btn_modifier.pack(pady=2, padx=5, fill=tk.X)

btn_supprimer = tk.Button(frame_boutons, text="Supprimer", command=supprimer_produit, bg='#e74c3c', fg='white')
btn_supprimer.pack(pady=2, padx=5, fill=tk.X)

btn_commande = tk.Button(frame_boutons, text="Vendre", command=passer_commande, bg='#2ecc71', fg='white')
btn_commande.pack(pady=2, padx=5, fill=tk.X)

btn_vider = tk.Button(frame_boutons, text="Vider champs", command=vider_champs, bg='#7f8c8d', fg='white')
btn_vider.pack(pady=2, padx=5, fill=tk.X)

frame_table = tk.LabelFrame(main_frame, text="📋 Liste des produits", font=('Arial', 12, 'bold'), bg='white')
frame_table.grid(row=0, column=1, rowspan=3, padx=5, pady=5, sticky="nsew")

scrollbar = tk.Scrollbar(frame_table)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

tree = ttk.Treeview(frame_table, columns=("ID", "Nom", "Prix", "Quantite", "Categorie"), 
                    show="headings", yscrollcommand=scrollbar.set, height=20)
tree.pack(fill=tk.BOTH, expand=True)

scrollbar.config(command=tree.yview)

tree.heading("ID", text="ID")
tree.heading("Nom", text="Nom")
tree.heading("Prix", text="Prix (DH)")
tree.heading("Quantite", text="Quantité")
tree.heading("Categorie", text="Catégorie")

tree.column("ID", width=50)
tree.column("Nom", width=150)
tree.column("Prix", width=80)
tree.column("Quantite", width=80)
tree.column("Categorie", width=100)

main_frame.columnconfigure(0, weight=1)
main_frame.columnconfigure(1, weight=2)
main_frame.rowconfigure(0, weight=1)
main_frame.rowconfigure(1, weight=1)
main_frame.rowconfigure(2, weight=1)

afficher_produits()

status_bar = tk.Label(root, text="Prêt", bd=1, relief=tk.SUNKEN, anchor=tk.W)
status_bar.pack(side=tk.BOTTOM, fill=tk.X)

def update_status():
    try:
        with open(FILE, "r", encoding="utf-8") as f:
            reader = csv.reader(f)
            count = sum(1 for row in reader) - 1
            status_bar.config(text=f"Total produits: {count}")
    except:
        status_bar.config(text="Erreur de chargement")
    root.after(5000, update_status)

update_status()

root.mainloop()