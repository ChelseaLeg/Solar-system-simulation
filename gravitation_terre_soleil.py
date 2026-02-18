#!/bin/python3

import pygame
import numpy as np
import time

# initialize pygame
pygame.init()

# define width of screen
width = 1400
# define height of screen
height = 800
screen_res = (width, height)

pygame.display.set_caption("Gravitation terre soleil")
screen = pygame.display.set_mode(screen_res)

# define colors
red = (255, 0, 0)
yellow = (255, 255, 0)
blue = (0, 0, 255)
black = (0, 0, 0)

pos_soleil = np.array([0., 0.]) # m
pos_terre = np.array([1.5e11, 0.]) # m
vitesse_terre = np.array([0., 30000]) # m/s
vitesse_soleil = np.array([0., 0.]) # m/s
# caméra
pos_cam = np.array([0., 0.]) # m
echelle_cam = 2.5e-9

# temps
echelle_temps = 1e6
# plus c'est gros plus la simulation est en accéléré, 1 = temps réel
# la terre met normalement 365 jrs pour faire une révolution soit 31536000 s ~= 3e7 s
# donc si on met 3e7 ici la terre mettra une seconde

# constantes
G = 6.664e-11 # m³/kg/s²
MASSE_SOLEIL = 2e30 # kg
MASSE_TERRE = 6e24 # kg
EARTH_RADIUS = 5
SUN_RADIUS = 5 * EARTH_RADIUS

prev_frame_time = time.time()
prev_energie_mecanique_terre = 0

def transfo_camera(pt):

	## Prend un point du monde (en mètres) et donne la position sur l'écran (en pixels)

	pt_rel = pt - pos_cam # on prend le point relatif à la position de la caméra
	pt_ech = pt_rel * echelle_cam # on met à l'échelle
	pt_int = pt_ech.astype(np.int32) # on arrondit
	pt_cen = pt_int + [width // 2, height // 2] # on met au centre de l'écran
	return pt_cen

def calcul_acceleration_astre(masse_autre_astre, vec_distance):
    distance = np.linalg.norm(vec_distance)
    norme_acceleration = G * masse_autre_astre / (distance ** 2) # m/s²
    vec_acceleration = norme_acceleration * (vec_distance / distance) # m/s²
    return vec_acceleration

def runge_kutta_4(y0, dy, dt):
    k1 = dy(0, y0)
    k2 = dy(dt/2, y0 + (dt/2) * k1)
    k3 = dy(dt/2, y0 + (dt/2) * k2)
    k4 = dy(dt, y0 + dt * k3)
    return y0 + (dt/6) * (k1 + 2 * k2 + 2 * k3 + k4)

def calcul_vitesse_astre(dt, acceleration, vitesse):
    return runge_kutta_4(vitesse, calcul_acceleration_astre, dt)

def calcul_position(dt, acceleration, position_initiale):
    return runge_kutta_4(calcul_vitesse_astre)

def calcul_position_terre(dt, vitesse_initiale, position_initiale, vec_terre_soleil):
    dist_terre_soleil = vec_terre_soleil / np.linalg.norm(vec_terre_soleil)
    norme_acceleration = G * MASSE_SOLEIL / (vec_terre_soleil ** 2)
    acceleration = lambda dt, v0 : norme_acceleration * (vec_terre_soleil / dist_terre_soleil)
    vitesse = lambda dt, p0 : calcul_vitesse_astre(dt, acceleration, vitesse_initiale)
    return runge_kutta_4(position_initiale, vitesse, dt)

# game loop
while True:
    # event loop
    for event in pygame.event.get():
        # check if a user wants to exit the game or not
        if event.type == pygame.QUIT:
            exit()

    # fill black color on screen
    screen.fill(black)

    now = time.time()
    dt = (now - prev_frame_time) * echelle_temps # s
    prev_frame_time = now

    vec_terre_soleil = pos_soleil - pos_terre # m
    dist_terre_soleil = np.linalg.norm(vec_terre_soleil) # m

    vec_soleil_terre = pos_terre - pos_soleil  # m
    dist_soleil_terre = np.linalg.norm(vec_soleil_terre)  # m

    pos_terre = calcul_position_terre(dt, vitesse_terre, pos_terre, vec_terre_soleil)

    acceleration_terre = G * MASSE_SOLEIL / (dist_terre_soleil ** 2) # m/s²
    vec_acceleration_terre = acceleration_terre * (vec_terre_soleil / dist_terre_soleil) # m/s²

    vitesse_terre += vec_acceleration_terre * dt # m/s

    acceleration_soleil = G * MASSE_TERRE / (dist_soleil_terre ** 2)  # m/s²
    vec_acceleration_soleil = acceleration_soleil * (vec_soleil_terre / dist_soleil_terre)  # m/s²

    vitesse_soleil += vec_acceleration_soleil * dt  # m/s
    pos_soleil += vitesse_soleil * dt  # m

    energie_cinetique_terre = 0.5 * MASSE_TERRE * (np.linalg.norm(vitesse_terre) ** 2) # J
    energie_potentielle_terre = MASSE_TERRE * acceleration_terre * dist_terre_soleil # J
    energie_mecanique_terre = energie_cinetique_terre + energie_potentielle_terre
    diff_energie_mecanique_terre = energie_mecanique_terre - prev_energie_mecanique_terre
    print(f"{energie_cinetique_terre:.8} {energie_potentielle_terre:.8} {energie_mecanique_terre:.8}")
    print(f"{diff_energie_mecanique_terre:.8}")
    prev_energie_mecanique_terre = energie_mecanique_terre

    pygame.draw.circle(
        surface=screen, color=yellow, center=transfo_camera(pos_soleil), radius=SUN_RADIUS)

    pygame.draw.circle(
        surface=screen, color=blue, center=transfo_camera(pos_terre), radius=EARTH_RADIUS)

    # update screen
    pygame.display.flip()
