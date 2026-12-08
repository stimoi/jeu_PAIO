# ==================================================================
# GUI générés par PyGUI Studio — projet « Mon jeu »
# Nécessite : pip install pygame-ce pygame_gui   (pygame_gui 0.6.9 ou plus récent)
# Dans votre code, utilisez :  gui.afficher()  gui.cacher()  gui.basculer()  gui.visible
#                              ui.<id_element>  (ex. ui.btn_jouer.set_text("Go"))
#                              GUIS["nom_du_gui"]  pour piloter un autre GUI
# ==================================================================
import functools
import math
from types import SimpleNamespace

import pygame
import pygame_gui
from pygame_gui.core import ObjectID

# ---- Code global du projet ----
# Variables de votre jeu (lues par les liaisons et le code des GUI)
joueur_pv = 72
score = 1250

GUIS = {}  # tous les GUI créés, par nom : GUIS["menu_pause"].afficher()

POLICES = [{"name": "noto_sans", "point_size": 15, "style": "regular"}]  # préchargées pour éviter les avertissements

THEME = {
    "defaults": {
        "colours": {
            "normal_bg": "#7a5530,#4e341c,90",
            "hovered_bg": "#8e6438,#5e4022,90",
            "active_bg": "#a8782f",
            "selected_bg": "#a8782f",
            "disabled_bg": "#55555580",
            "dark_bg": "#2e2014f0",
            "normal_text": "#f3e2c0",
            "hovered_text": "#f3e2c0",
            "active_text": "#f3e2c0",
            "selected_text": "#f3e2c0",
            "disabled_text": "#888888",
            "normal_border": "#c9a25a",
            "hovered_border": "#d9a441",
            "active_border": "#d9a441",
            "selected_border": "#d9a441",
            "text_cursor": "#d9a441",
            "link_text": "#d9a441",
            "link_hover": "#f3e2c0",
            "filled_bar": "#d9a441",
            "unfilled_bar": "#1d140c"
        },
        "font": {
            "name": "noto_sans",
            "size": "15",
            "bold": "0",
            "italic": "0"
        }
    },
    "button": {
        "misc": {
            "shape": "rounded_rectangle",
            "shape_corner_radius": "4",
            "border_width": "2",
            "shadow_width": "0"
        }
    },
    "panel": {
        "misc": {
            "shape": "rounded_rectangle",
            "shape_corner_radius": "6",
            "border_width": "2",
            "shadow_width": "0"
        }
    },
    "window": {
        "misc": {
            "shape": "rounded_rectangle",
            "shape_corner_radius": "4",
            "border_width": "2"
        }
    },
    "progress_bar": {
        "colours": {
            "filled_bar": "#d9a441",
            "unfilled_bar": "#1d140c"
        },
        "misc": {
            "shape": "rounded_rectangle",
            "shape_corner_radius": "4",
            "border_width": "2",
            "shadow_width": "0"
        }
    },
    "label": {
        "colours": {
            "dark_bg": "#00000000"
        }
    },
    "text_entry_line": {
        "colours": {
            "dark_bg": "#2e2014f0"
        },
        "misc": {
            "shape": "rounded_rectangle",
            "shape_corner_radius": "4",
            "shadow_width": "0"
        }
    },
    "drop_down_menu": {
        "misc": {
            "shape": "rounded_rectangle",
            "shape_corner_radius": "4",
            "shadow_width": "0"
        }
    },
    "horizontal_slider": {
        "misc": {
            "shape": "rounded_rectangle",
            "shape_corner_radius": "4",
            "shadow_width": "0"
        }
    },
    "@menu": {
        "colours": {
            "normal_bg": "#2bd9b9",
            "hovered_bg": "#5de8cf",
            "active_bg": "#1f9e89",
            "normal_text": "#0d1f1c",
            "hovered_text": "#0d1f1c",
            "active_text": "#ffffff",
            "normal_border": "#2bd9b9"
        },
        "font": {
            "name": "noto_sans",
            "size": "18",
            "bold": "1",
            "italic": "0"
        }
    },
    "#barre_vie": {
        "colours": {
            "filled_bar": "#ff6b5b"
        }
    },
    "#barre_vie_2": {
        "colours": {
            "filled_bar": "#1f9e89"
        }
    },
    "#barre_vie_2_2": {
        "colours": {
            "filled_bar": "#ffd166"
        }
    },
    "#barre_vie_2_3": {
        "colours": {
            "filled_bar": "#2bd9b9"
        }
    }
}


def charger_theme(manager, theme=THEME):
    """Charge le thème. À appeler AVANT de créer les GUI."""
    try:
        manager.get_theme().load_theme(theme)
    except Exception:  # anciennes versions de pygame_gui : passage par un fichier
        import json, tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
            json.dump(theme, f)
        manager.get_theme().load_theme(f.name)
    try:
        manager.preload_fonts(POLICES)
    except Exception:
        pass


def saisie_active(manager):
    """Vrai si une zone de saisie a le focus (évite de déclencher les raccourcis en tapant)."""
    focus = manager.get_focus_set() or set()
    return any(isinstance(e, (pygame_gui.elements.UITextEntryLine, pygame_gui.elements.UITextEntryBox)) for e in focus)


def evaluer(gui, expression, defaut=None):
    """Évalue une expression Python avec les variables du jeu (gui.contexte, ex. globals())."""
    try:
        return eval(expression, gui.contexte)
    except Exception:
        return defaut


def afficher_gui(gui):
    if gui.visible:
        return
    gui.visible = True
    for e in gui._racines:
        e.show()
    for e in gui._caches:
        e.hide()
    if gui.sur_ouverture:
        gui.sur_ouverture()


def cacher_gui(gui):
    if not gui.visible:
        return
    gui.visible = False
    for e in gui._racines:
        e.hide()
    if gui.sur_fermeture:
        gui.sur_fermeture()


def basculer_gui(gui):
    if gui.visible:
        cacher_gui(gui)
    else:
        afficher_gui(gui)


def creer_hud(manager, contexte=None):
    """Crée le GUI « hud » (toujours visible). Renvoie l'objet gui."""
    gui = SimpleNamespace(
        nom="hud", manager=manager, contexte=contexte if contexte is not None else {},
        ui=SimpleNamespace(), visible=True, bloquant=False, temps=0.0, _minuterie_faite=False,
        _racines=[], _caches=[], sur_ouverture=None, sur_fermeture=None,
    )
    gui.afficher = functools.partial(afficher_gui, gui)
    gui.cacher = functools.partial(cacher_gui, gui)
    gui.basculer = functools.partial(basculer_gui, gui)
    ui, m = gui.ui, gui.manager
    ui.panneau = pygame_gui.elements.UIPanel(
        relative_rect=pygame.Rect(704, 14, 241, 138),
        manager=m,
        object_id=ObjectID(class_id=None, object_id="#panneau"),
    )
    gui._racines.append(ui.panneau)
    ui.barre_vie = pygame_gui.elements.UIProgressBar(
        relative_rect=pygame.Rect(12, 11, 156, 24),
        manager=m,
        container=ui.panneau,
        object_id=ObjectID(class_id=None, object_id="#barre_vie"),
    )
    ui.barre_vie.maximum_progress = 10
    ui.barre_vie.set_current_progress(8)
    ui.barre_vie_2 = pygame_gui.elements.UIProgressBar(
        relative_rect=pygame.Rect(12, 42, 156, 24),
        manager=m,
        container=ui.panneau,
        object_id=ObjectID(class_id=None, object_id="#barre_vie_2"),
    )
    ui.barre_vie_2.maximum_progress = 10
    ui.barre_vie_2.set_current_progress(7)
    ui.barre_vie_2_2 = pygame_gui.elements.UIProgressBar(
        relative_rect=pygame.Rect(12, 72, 156, 24),
        manager=m,
        container=ui.panneau,
        object_id=ObjectID(class_id=None, object_id="#barre_vie_2_2"),
    )
    ui.barre_vie_2_2.maximum_progress = 10
    ui.barre_vie_2_2.set_current_progress(7)
    ui.barre_vie_2_3 = pygame_gui.elements.UIProgressBar(
        relative_rect=pygame.Rect(12, 101, 156, 24),
        manager=m,
        container=ui.panneau,
        object_id=ObjectID(class_id=None, object_id="#barre_vie_2_3"),
    )
    ui.barre_vie_2_3.maximum_progress = 10
    ui.barre_vie_2_3.set_current_progress(7)
    ui.barre_1_texte = pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect(175, 12, 58, 20),
        text="Force",
        manager=m,
        container=ui.panneau,
        object_id=ObjectID(class_id=None, object_id="#barre_1_texte"),
    )
    ui.barre_2_texte = pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect(174, 43, 58, 20),
        text="QI",
        manager=m,
        container=ui.panneau,
        object_id=ObjectID(class_id=None, object_id="#barre_2_texte"),
    )
    ui.barre_3_texte = pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect(173, 73, 58, 20),
        text="Combat",
        manager=m,
        container=ui.panneau,
        object_id=ObjectID(class_id=None, object_id="#barre_3_texte"),
    )
    ui.barre_4_texte = pygame_gui.elements.UILabel(
        relative_rect=pygame.Rect(172, 103, 70, 20),
        text="Technique",
        manager=m,
        container=ui.panneau,
        object_id=ObjectID(class_id=None, object_id="#barre_4_texte"),
    )
    ui.barre = pygame_gui.elements.UIProgressBar(
        relative_rect=pygame.Rect(24, 8, 220, 26),
        manager=m,
        object_id=ObjectID(class_id=None, object_id="#barre"),
    )
    ui.barre.maximum_progress = 100
    ui.barre.set_current_progress(65)
    gui._racines.append(ui.barre)
    GUIS[gui.nom] = gui
    return gui


def evenement_hud(gui, event):
    """À appeler pour chaque événement. Renvoie True si consommé."""
    ui = gui.ui
    consomme = False
    return consomme


def maj_hud(gui, dt):
    """À appeler à chaque image (dt en secondes)."""
    ui = gui.ui
    gui.temps += dt
    if gui.visible:
        valeur = evaluer(gui, "force")
        if valeur is not None:
            ui.barre_vie.set_current_progress(float(valeur))
        valeur = evaluer(gui, "qi")
        if valeur is not None:
            ui.barre_vie_2.set_current_progress(float(valeur))
        valeur = evaluer(gui, "combat")
        if valeur is not None:
            ui.barre_vie_2_2.set_current_progress(float(valeur))
        valeur = evaluer(gui, "technique")
        if valeur is not None:
            ui.barre_vie_2_3.set_current_progress(float(valeur))

