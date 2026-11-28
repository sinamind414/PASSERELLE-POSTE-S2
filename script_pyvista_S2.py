# -*- coding: utf-8 -*-
"""Passerelle P1-P15 + convoi 14 m sur le MNT réel S2 (GeoTIFF) — export GLB."""
import os
import csv
import zipfile
import numpy as np
import pyvista as pv
import rasterio
from pyproj import Transformer
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.interpolate import RegularGridInterpolator

BASE = r"C:\Users\zakaria\Desktop\DOSSIER PASSERELLE POSTE S2"
CHEMIN_MNT_TIF = r"C:\Users\zakaria\Downloads\DOSSIER PASERRELLE S2\MNT_S2_geotiff.tif"
CHEMIN_TEXTURE_GE = r"C:\Users\zakaria\Downloads\DOSSIER PASERRELLE S2\RELIEF_3D_MNT_S2.png"
GLB = os.path.join(BASE, "scene_passerelle_MNT_S2.glb")

PENTE_DEG = -3.4                     # Pente réelle du projet (~5 m sur 84 m, 7,6-8,4 %)
AZIMUT_DEG = 0.0
NB_PILES = 15
ESPACEMENT_PILES = 6.0               # 14 intervalles x 6 m = 84 m (cheminement réel)
HAUTEUR_GARDE_SOL = 10.0             # Intrados P1 ~ +27,2 m (tablier officiel +27,55 m)
ANCRAGE_FONDATION = 2.0
LONGUEUR_CONVOI = 14.0
LARGEUR_CONVOI = 3.2
HAUTEUR_CONVOI = 3.8
POSITION_CONVOI_S = 45.0

SEUIL_ERR_PX = 15.0
SEUIL_ERR_M = 3.0
REFITTER_SANS_OUTLIERS = False
CHEMIN_EXPORT_CSV_PROFIL = os.path.join(BASE, "profil_en_long_continu.csv")
CHEMIN_EXPORT_KMZ = os.path.join(BASE, "passerelle_P1_P15_wgs84.kmz")
EPSG_MNT = None                      # GeoTIFF sans CRS -> ancrage GPS direct ci-dessous
ALTITUDE_MODE_KML = "absolute"
P1_LONLAT = (35.8060458, -0.2617112)  # (lat, lon) du poste S2 via Google Maps


def charger_mnt_geotiff(chemin, bande=1, pas=1):
    with rasterio.open(chemin) as src:
        z = src.read(bande, masked=True).astype(float)
        transform = src.transform
        z_sub = z[::pas, ::pas]
        rows, cols = np.indices(z_sub.shape)
        xs, ys = rasterio.transform.xy(transform, rows * pas, cols * pas, offset="center")
        X = np.asarray(xs, dtype=float).reshape(z_sub.shape)
        Y = np.asarray(ys, dtype=float).reshape(z_sub.shape)
        valid = np.ma.compressed(z_sub)
        z_moy = float(np.mean(valid)) if valid.size else 0.0
        Z = np.ma.filled(z_sub, z_moy)
        x0, y0 = float(X[0, 0]), float(Y[0, 0])
        X_rel, Y_rel = X - x0, Y - y0
        x_1d, y_1d = X_rel[0, :], Y_rel[:, 0]
        if x_1d[0] > x_1d[-1]:
            x_1d = x_1d[::-1]; X_rel = X_rel[:, ::-1]; Y_rel = Y_rel[:, ::-1]; Z = Z[:, ::-1]
        if y_1d[0] > y_1d[-1]:
            y_1d = y_1d[::-1]; X_rel = X_rel[::-1, :]; Y_rel = Y_rel[::-1, :]; Z = Z[::-1, :]
        X_ij = np.transpose(X_rel, (1, 0)); Y_ij = np.transpose(Y_rel, (1, 0)); Z_ij = np.transpose(Z, (1, 0))
        grid = pv.StructuredGrid(X_ij, Y_ij, Z_ij)
        interp = RegularGridInterpolator((x_1d, y_1d), Z_ij, bounds_error=False, fill_value=None)
        return grid, interp, (x0, y0), (x_1d, y_1d)


def _normaliser_points_2d(pts: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Normalisation isotrope de Hartley pour des points 2D (N >= 4)."""
    pts = np.asarray(pts, dtype=float)
    centroid = np.mean(pts, axis=0)
    shifted = pts - centroid
    dist_moy = np.mean(np.linalg.norm(shifted, axis=1))
    scale = (np.sqrt(2.0) / dist_moy) if dist_moy > 1e-12 else 1.0
    T = np.array([
        [scale, 0.0, -scale * centroid[0]],
        [0.0, scale, -scale * centroid[1]],
        [0.0, 0.0,   1.0],
    ], dtype=float)
    homog = np.column_stack([pts, np.ones(len(pts))])
    pts_norm = (T @ homog.T).T
    return pts_norm[:, :2], T


def homographie(src_xy: np.ndarray, dst_px: np.ndarray) -> np.ndarray:
    """Homographie 3x3 (X,Y)->(u,v) par SVD + normalisation de Hartley, N>=4."""
    src_xy = np.asarray(src_xy, dtype=float)
    dst_px = np.asarray(dst_px, dtype=float)
    if len(src_xy) < 4 or len(dst_px) < 4 or len(src_xy) != len(dst_px):
        raise ValueError("Il faut au moins 4 paires de points d'amers correspondants (N >= 4).")
    src_norm, T_src = _normaliser_points_2d(src_xy)
    dst_norm, T_dst = _normaliser_points_2d(dst_px)
    A = []
    for (x, y), (u, v) in zip(src_norm, dst_norm):
        A.append([-x, -y, -1.0, 0.0, 0.0, 0.0, u*x, u*y, u])
        A.append([0.0, 0.0, 0.0, -x, -y, -1.0, v*x, v*y, v])
    _, _, Vt = np.linalg.svd(np.asarray(A, dtype=float))
    H_norm = Vt[-1].reshape(3, 3)
    H = np.linalg.inv(T_dst) @ H_norm @ T_src
    if abs(H[2, 2]) > 1e-15:
        H = H / H[2, 2]
    return H


def evaluer_rmse_homographie(H, amers_monde, amers_px):
    """Erreur résiduelle par amer + RMSE global en pixels et en mètres (via H^-1)."""
    amers_monde = np.asarray(amers_monde, dtype=float)
    amers_px = np.asarray(amers_px, dtype=float)
    n = len(amers_monde)
    homog_monde = np.column_stack([amers_monde, np.ones(n)])
    proj_px = (H @ homog_monde.T).T
    pred_px = proj_px[:, :2] / proj_px[:, 2:3]
    err_px = pred_px - amers_px
    dist_px = np.linalg.norm(err_px, axis=1)
    rmse_px = float(np.sqrt(np.mean(dist_px**2)))
    H_inv = np.linalg.inv(H)
    homog_px = np.column_stack([amers_px, np.ones(n)])
    proj_monde = (H_inv @ homog_px.T).T
    pred_monde = proj_monde[:, :2] / proj_monde[:, 2:3]
    err_m = pred_monde - amers_monde
    dist_m = np.linalg.norm(err_m, axis=1)
    rmse_m = float(np.sqrt(np.mean(dist_m**2)))
    print("=== Controle qualite recalage 4 points d'amers ===")
    for idx in range(n):
        print("  Amer %d : ecart = %.2f px | %.2f m" % (idx + 1, dist_px[idx], dist_m[idx]))
    print("  -> RMSE global : %.2f px | %.2f m" % (rmse_px, rmse_m))
    return {"rmse_px": rmse_px, "rmse_m": rmse_m, "dist_px": dist_px, "dist_m": dist_m}


def detecter_outliers_amers(amers_monde, amers_px, metriques_rmse,
                            seuil_px=15.0, seuil_m=3.0, refitter_sans_outliers=False):
    """Signale les amers dépassant les seuils ; refit optionnel sur les inliers."""
    dist_px = np.asarray(metriques_rmse["dist_px"], dtype=float)
    dist_m = np.asarray(metriques_rmse["dist_m"], dtype=float)
    masque = (dist_px > seuil_px) | (dist_m > seuil_m)
    out = np.where(masque)[0]
    inl = np.where(~masque)[0]
    print("=== Detection outliers (seuils : %.1f px / %.2f m) ===" % (seuil_px, seuil_m))
    if len(out) == 0:
        print("  Aucun point d'amer aberrant detecte.")
    else:
        for idx in out:
            print("  [OUTLIER] Amer %d : %.2f px | %.2f m" % (idx+1, dist_px[idx], dist_m[idx]))
    H_corrige, metriques_inliers = None, None
    if refitter_sans_outliers and len(out) > 0:
        if len(inl) >= 4:
            H_corrige = homographie(np.asarray(amers_monde)[inl], np.asarray(amers_px)[inl])
            print("  -> Recalcul homographie sur %d inliers :" % len(inl))
            metriques_inliers = evaluer_rmse_homographie(
                H_corrige, np.asarray(amers_monde)[inl], np.asarray(amers_px)[inl])
        else:
            print("  [ATTENTION] Recalcul annule : %d inlier(s), minimum 4." % len(inl))
    return {"indices_outliers": out, "indices_inliers": inl,
            "H_corrige": H_corrige, "metriques_inliers": metriques_inliers}


def projeter_texture_google_earth(mesh_mnt, texture, amers_monde_rel, amers_px,
                                  seuil_px=15.0, seuil_m=3.0, refitter_sans_outliers=False):
    """Homographie + RMSE + outliers + UV sur le MNT -> (mesh, metriques, rapport)."""
    H = homographie(amers_monde_rel, amers_px)
    metriques = evaluer_rmse_homographie(H, amers_monde_rel, amers_px)
    rapport = detecter_outliers_amers(amers_monde_rel, amers_px, metriques,
                                      seuil_px, seuil_m, refitter_sans_outliers)
    H_final = rapport["H_corrige"] if rapport["H_corrige"] is not None else H
    img = texture.to_array()
    h, w = img.shape[:2]
    pts = mesh_mnt.points
    homog = np.column_stack([pts[:, 0], pts[:, 1], np.ones(len(pts))])
    proj = (H_final @ homog.T).T
    u_px = proj[:, 0] / proj[:, 2]; v_px = proj[:, 1] / proj[:, 2]
    mesh_mnt.active_texture_coordinates = np.column_stack([u_px/w, 1.0 - v_px/h])
    return mesh_mnt, metriques, rapport


def construire(interp, p1=(0.0, 0.0)):
    pr = np.deg2rad(PENTE_DEG); az = np.deg2rad(AZIMUT_DEG)
    u = np.array([np.cos(az), np.sin(az), 0.0])
    x0, y0 = p1
    zsol1 = float(interp([[x0, y0]])[0])
    ztab1 = zsol1 + HAUTEUR_GARDE_SOL
    piles, lc, lt = [], [], []
    for i in range(NB_PILES):
        d = i * ESPACEMENT_PILES
        px, py = x0 + d*u[0], y0 + d*u[1]
        zs = float(interp([[px, py]])[0])
        zt = ztab1 + d*np.tan(pr)
        zp = zs - ANCRAGE_FONDATION
        hp = max(zt - zp, 1.0)
        piles.append(pv.Cylinder(center=(px, py, zp+hp/2), direction=(0,0,1), radius=0.75, height=hp))
        lc.append([px, py, zt+2.5]); lt.append(f"P{i+1}")
    Lh = (NB_PILES-1)*ESPACEMENT_PILES
    Lt = Lh/np.cos(pr) + 6.0
    cd = Lh/2.0
    ct = np.array([x0+cd*u[0], y0+cd*u[1], ztab1+cd*np.tan(pr)-0.6])
    tab = pv.Cube(center=(0,0,0), x_length=Lt, y_length=5.5, z_length=1.2)
    tab.rotate_y(-PENTE_DEG, inplace=True); tab.rotate_z(AZIMUT_DEG, inplace=True); tab.translate(ct, inplace=True)
    n = np.array([-np.sin(pr)*np.cos(az), -np.sin(pr)*np.sin(az), np.cos(pr)])
    dc = POSITION_CONVOI_S*np.cos(pr)
    pc = np.array([x0+dc*u[0], y0+dc*u[1], ztab1+dc*np.tan(pr)])
    cc = pc + n*(HAUTEUR_CONVOI/2)
    conv = pv.Cube(center=(0,0,0), x_length=LONGUEUR_CONVOI, y_length=LARGEUR_CONVOI, z_length=HAUTEUR_CONVOI)
    conv.rotate_y(-PENTE_DEG, inplace=True); conv.rotate_z(AZIMUT_DEG, inplace=True); conv.translate(cc, inplace=True)
    return piles, tab, conv, np.array(lc), lt


def calculer_et_afficher_profil_en_long(interpolateur_z, p1_xy_rel=(0.0, 0.0),
                                        nb_echantillons_profil=300,
                                        chemin_image_profil="profil_en_long_P1_P15.png"):
    """Profil en long MNT / tablier / garde au sol sous P1-P15 + graphique."""
    pente_rad = np.deg2rad(PENTE_DEG)
    az_rad = np.deg2rad(AZIMUT_DEG)
    u_horiz = np.array([np.cos(az_rad), np.sin(az_rad)])
    x0, y0 = float(p1_xy_rel[0]), float(p1_xy_rel[1])
    z_sol_p1 = float(interpolateur_z([[x0, y0]])[0])
    z_intrados_p1 = z_sol_p1 + HAUTEUR_GARDE_SOL - 1.2
    Lh = (NB_PILES - 1) * ESPACEMENT_PILES
    d_vals = np.linspace(0.0, Lh, nb_echantillons_profil)
    xy = np.column_stack([x0 + d_vals*u_horiz[0], y0 + d_vals*u_horiz[1]])
    z_sol_profil = interpolateur_z(xy).astype(float)
    z_tab_profil = z_intrados_p1 + d_vals*np.tan(pente_rad)
    d_piles = np.arange(NB_PILES)*ESPACEMENT_PILES
    xy_p = np.column_stack([x0 + d_piles*u_horiz[0], y0 + d_piles*u_horiz[1]])
    z_sol_p = interpolateur_z(xy_p).astype(float)
    z_tab_p = z_intrados_p1 + d_piles*np.tan(pente_rad)
    garde_p = z_tab_p - z_sol_p
    print("=== Profil en long P1-P15 (intrados %.1f deg) ===" % PENTE_DEG)
    print("%-5s | %9s | %10s | %10s | %10s" % ("Pile","Dist. (m)","Z_sol (m)","Z_tab (m)","Garde (m)"))
    print("-"*58)
    for i in range(NB_PILES):
        print("P%-4d | %9.2f | %10.2f | %10.2f | %10.2f" % (
            i+1, d_piles[i], z_sol_p[i], z_tab_p[i], garde_p[i]))

    fig, ax = plt.subplots(figsize=(12, 5.5))
    ax.plot(d_vals, z_sol_profil, color="#6d4c41", lw=2.2, label="Sol (MNT)")
    ax.fill_between(d_vals, z_sol_profil.min()-5.0, z_sol_profil, color="#a1887f", alpha=0.25)
    ax.plot(d_vals, z_tab_profil, color="#1e88e5", lw=2.2, ls="--", label="Tablier (%.1f deg)" % PENTE_DEG)
    for i in range(NB_PILES):
        ax.vlines(d_piles[i], ymin=z_sol_p[i], ymax=z_tab_p[i], color="#e53935", lw=1.6, alpha=0.85)
        ax.scatter([d_piles[i]], [z_sol_p[i]], color="#3e2723", s=28, zorder=5)
        ax.scatter([d_piles[i]], [z_tab_p[i]], color="#0d47a1", s=28, zorder=5)
        ax.annotate("P%d\n%.1fm" % (i+1, garde_p[i]), xy=(d_piles[i], z_tab_p[i]),
                    xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8, color="#0d47a1")
    ax.set_title("Profil en long sous la passerelle (P1-P15) — Sol, tablier et garde au sol")
    ax.set_xlabel("Distance horizontale depuis P1 (m)")
    ax.set_ylabel("Altitude Z (m)")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="best")
    plt.tight_layout()
    if chemin_image_profil:
        plt.savefig(chemin_image_profil, dpi=200)
        print("Profil en long enregistre :", chemin_image_profil)
    plt.close(fig)
    return {"d_profil_m": d_vals, "z_sol_profil_m": z_sol_profil,
            "z_tablier_profil_m": z_tab_profil, "garde_profil_m": z_tab_profil - z_sol_profil,
            "d_piles_m": d_piles, "z_sol_piles_m": z_sol_p,
            "z_tablier_piles_m": z_tab_p, "garde_piles_m": garde_p}


def exporter_profil_en_long_csv(profil_data, p1_xy_rel=(0.0, 0.0),
                                origine_xy=(0.0, 0.0), chemin_csv="profil_en_long_continu.csv"):
    """Exporte le profil continu (distance, X/Y rel/abs, Z sol, Z tablier, garde)."""
    if not chemin_csv or not profil_data:
        return
    az = np.deg2rad(AZIMUT_DEG)
    u = np.array([np.cos(az), np.sin(az)])
    d_vals = np.asarray(profil_data["d_profil_m"], dtype=float)
    zs = np.asarray(profil_data["z_sol_profil_m"], dtype=float)
    zt = np.asarray(profil_data["z_tablier_profil_m"], dtype=float)
    gd = np.asarray(profil_data["garde_profil_m"], dtype=float)
    x0, y0 = float(p1_xy_rel[0]), float(p1_xy_rel[1])
    xo, yo = float(origine_xy[0]), float(origine_xy[1])
    xr, yr = x0 + d_vals*u[0], y0 + d_vals*u[1]
    champs = ["distance_horiz_m", "x_rel_m", "y_rel_m", "x_abs", "y_abs",
              "z_sol_m", "z_tablier_m", "garde_au_sol_m"]
    with open(chemin_csv, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=champs, delimiter=";")
        w.writeheader()
        for i in range(len(d_vals)):
            w.writerow({"distance_horiz_m": round(float(d_vals[i]), 4),
                        "x_rel_m": round(float(xr[i]), 4), "y_rel_m": round(float(yr[i]), 4),
                        "x_abs": round(float(xr[i]+xo), 4), "y_abs": round(float(yr[i]+yo), 4),
                        "z_sol_m": round(float(zs[i]), 4), "z_tablier_m": round(float(zt[i]), 4),
                        "garde_au_sol_m": round(float(gd[i]), 4)})
    print("Export CSV du profil en long termine :", chemin_csv)


def construire_amenagement_complet(plotter, mnt, texture_ge, interpolateur_z, p1_xy_rel=(0.0, 0.0)):
    """Aménagement complet type Google Earth : ambiance, piles détaillées, tablier équipé, convoi, végétation."""
    pente_rad = np.deg2rad(PENTE_DEG)
    az_rad = np.deg2rad(AZIMUT_DEG)
    u_horiz = np.array([np.cos(az_rad), np.sin(az_rad), 0.0])
    v_lat = np.array([-np.sin(az_rad), np.cos(az_rad), 0.0])
    n_tab = np.array([-np.sin(pente_rad)*np.cos(az_rad), -np.sin(pente_rad)*np.sin(az_rad), np.cos(pente_rad)])
    u_pente = np.array([np.cos(pente_rad)*np.cos(az_rad), np.cos(pente_rad)*np.sin(az_rad), np.sin(pente_rad)])
    x0, y0 = float(p1_xy_rel[0]), float(p1_xy_rel[1])
    z_sol_p1 = float(interpolateur_z([[x0, y0]])[0])
    z_tab_p1 = z_sol_p1 + HAUTEUR_GARDE_SOL
    Lh = (NB_PILES-1)*ESPACEMENT_PILES
    Lt = Lh/np.cos(pente_rad) + 6.0
    ep, lg = 1.2, 6.0

    plotter.set_background(color="#d6eaf8", top="#2e86c1")
    plotter.enable_shadows()
    soleil = pv.Light(position=(x0+150, y0-180, z_sol_p1+220),
                      focal_point=(x0+Lh/2, y0, z_sol_p1-20), color="white", intensity=1.1)
    plotter.add_light(soleil)
    plotter.add_mesh(mnt, texture=texture_ge, smooth_shading=True, name="MNT_GE")

    for i in range(NB_PILES):
        d = i*ESPACEMENT_PILES
        px, py = x0+d*u_horiz[0], y0+d*u_horiz[1]
        zs = float(interpolateur_z([[px, py]])[0])
        zt = z_tab_p1 + d*np.tan(pente_rad) - ep
        zp = zs - ANCRAGE_FONDATION
        hf = max(zt-zp, 1.0)
        fut = pv.Cylinder(center=(px, py, zp+hf/2), direction=(0,0,1), radius=0.7, height=hf)
        plotter.add_mesh(fut, color="#b2babb", pbr=True, roughness=0.85, name="Fut_P%d"%(i+1))
        sem = pv.Cube(center=(px, py, zs-0.3), x_length=3.2, y_length=3.2, z_length=1.0)
        sem.rotate_z(AZIMUT_DEG, point=(px, py, zs-0.3), inplace=True)
        plotter.add_mesh(sem, color="#7f8c8d", pbr=True, roughness=0.9, name="Semelle_P%d"%(i+1))
        ch = pv.Cube(center=(0,0,0), x_length=2.2, y_length=lg+0.6, z_length=0.9)
        ch.rotate_y(-PENTE_DEG, inplace=True); ch.rotate_z(AZIMUT_DEG, inplace=True)
        ch.translate((px, py, zt-0.3), inplace=True)
        plotter.add_mesh(ch, color="#95a5a6", pbr=True, roughness=0.8, name="Chevetre_P%d"%(i+1))

    cd = Lh/2
    ct = np.array([x0+cd*u_horiz[0], y0+cd*u_horiz[1], z_tab_p1+cd*np.tan(pente_rad)-ep/2])
    tab = pv.Cube(center=(0,0,0), x_length=Lt, y_length=lg, z_length=ep)
    tab.rotate_y(-PENTE_DEG, inplace=True); tab.rotate_z(AZIMUT_DEG, inplace=True); tab.translate(ct, inplace=True)
    plotter.add_mesh(tab, color="#bdc3c7", pbr=True, roughness=0.75, name="Tablier_Beton")
    chaussee = pv.Cube(center=(0,0,0), x_length=Lt-0.2, y_length=lg-0.8, z_length=0.12)
    chaussee.rotate_y(-PENTE_DEG, inplace=True); chaussee.rotate_z(AZIMUT_DEG, inplace=True)
    chaussee.translate(ct + n_tab*(ep/2+0.06), inplace=True)
    plotter.add_mesh(chaussee, color="#2c3e50", pbr=True, roughness=0.9, name="Chaussee")
    for cote, nom in [(-1,"Gauche"),(1,"Droit")]:
        gc = pv.Cube(center=(0,0,0), x_length=Lt, y_length=0.15, z_length=1.1)
        gc.rotate_y(-PENTE_DEG, inplace=True); gc.rotate_z(AZIMUT_DEG, inplace=True)
        dec = v_lat*(cote*(lg/2-0.15)) + n_tab*(ep/2+0.55)
        gc.translate(ct+dec, inplace=True)
        plotter.add_mesh(gc, color="#ecf0f1", pbr=True, metallic=0.4, roughness=0.4, name="GardeCorps_"+nom)

    dc = POSITION_CONVOI_S*np.cos(pente_rad)
    pc = np.array([x0+dc*u_horiz[0], y0+dc*u_horiz[1], z_tab_p1+dc*np.tan(pente_rad)+0.12])
    rem = pv.Cube(center=(0,0,0), x_length=10.5, y_length=2.6, z_length=2.8)
    rem.rotate_y(-PENTE_DEG, inplace=True); rem.rotate_z(AZIMUT_DEG, inplace=True)
    rem.translate(pc - u_pente*1.7 + n_tab*1.9, inplace=True)
    plotter.add_mesh(rem, color="#e67e22", pbr=True, roughness=0.4, name="Convoi_Remorque")
    cab = pv.Cube(center=(0,0,0), x_length=3.2, y_length=2.5, z_length=3.1)
    cab.rotate_y(-PENTE_DEG, inplace=True); cab.rotate_z(AZIMUT_DEG, inplace=True)
    cab.translate(pc + u_pente*5.4 + n_tab*1.85, inplace=True)
    plotter.add_mesh(cab, color="#c0392b", pbr=True, roughness=0.35, name="Convoi_Cabine")

    rng = np.random.default_rng(42)
    bd = mnt.bounds
    ok = 0
    for k in range(60):
        ax = rng.uniform(bd[0]+5, bd[1]-5); ay = rng.uniform(bd[2]+5, bd[3]-5)
        rel = np.array([ax-x0, ay-y0, 0.0])
        if abs(float(np.dot(rel, v_lat))) < 12.0: continue
        az_sol = float(interpolateur_z([[ax, ay]])[0])
        h = rng.uniform(4.5, 9.0)
        tr = pv.Cylinder(center=(ax,ay,az_sol+h*0.2), direction=(0,0,1), radius=0.25, height=h*0.4)
        ho = pv.Cone(center=(ax,ay,az_sol+h*0.65), direction=(0,0,1), height=h*0.7, radius=h*0.28, resolution=8)
        plotter.add_mesh(tr, color="#6e2c00", name="Tronc_%d"%k)
        plotter.add_mesh(ho, color="#1e8449", name="Arbre_%d"%k)
        ok += 1
    print("Amenagement complet: 15 piles detaillees, tablier equipé, convoi articule, %d arbres" % ok)


def _fusionner_maillages_passerelle(piles, tablier, convoi):
    """Fusionne piles + tablier + convoi en un seul maillage surfacique."""
    meshes = [m.triangulate().extract_surface() for m in [*piles, tablier, convoi]]
    merged = meshes[0]
    for m in meshes[1:]:
        merged = merged.merge(m)
    return merged.triangulate().extract_surface()


def exporter_passerelle_kmz(piles, tablier, convoi, p1_xy_abs, z_p1_m,
                            epsg_source=None, chemin_kmz=CHEMIN_EXPORT_KMZ,
                            altitude_mode="absolute", p1_lonlat=None):
    """Export KMZ géoréférencé WGS84 (doc.kml + models/passerelle_3d.obj)."""
    if not chemin_kmz:
        return
    if epsg_source and p1_lonlat is None:
        tr = Transformer.from_crs(epsg_source, "EPSG:4326", always_xy=True)
        lon_p1, lat_p1 = tr.transform(float(p1_xy_abs[0]), float(p1_xy_abs[1]))
    else:
        lat_p1, lon_p1 = (p1_lonlat or P1_LONLAT)
    heading = (90.0 - AZIMUT_DEG) % 360.0
    tilt_kml = -PENTE_DEG
    tmp = os.path.join(BASE, "_export_kmz_tmp")
    os.makedirs(tmp, exist_ok=True)
    obj_local = os.path.join(tmp, "passerelle_3d.obj")
    glb_local = os.path.join(tmp, "passerelle_3d.glb")
    mesh = _fusionner_maillages_passerelle(piles, tablier, convoi)
    mesh.translate((-p1_xy_abs[0], -p1_xy_abs[1], -z_p1_m), inplace=True)
    mesh.save(obj_local)
    pv_plot = pv.Plotter(off_screen=True)
    pv_plot.add_mesh(mesh, color="#9aa5a8", smooth_shading=True)
    pv_plot.export_gltf(glb_local, inline_data=True, rotate_scene=False, save_normals=True)
    pv_plot.close()
    alt = float(z_p1_m) if altitude_mode == "absolute" else float(HAUTEUR_GARDE_SOL)
    kml = f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>Passerelle 3D (P1-P15) + Convoi 14 m</name>
    <description>Ouvrage a {PENTE_DEG} deg — ancrage P1 = {lat_p1:.8f}, {lon_p1:.8f}</description>
    <Placemark>
      <name>Passerelle P1-P15 (pente {PENTE_DEG} deg)</name>
      <Model id="passerelle_model">
        <altitudeMode>{altitude_mode}</altitudeMode>
        <Location>
          <longitude>{lon_p1:.8f}</longitude>
          <latitude>{lat_p1:.8f}</latitude>
          <altitude>{alt:.3f}</altitude>
        </Location>
        <Orientation>
          <heading>{heading:.3f}</heading>
          <tilt>{tilt_kml:.3f}</tilt>
          <roll>0.0</roll>
        </Orientation>
        <Scale><x>1.0</x><y>1.0</y><z>1.0</z></Scale>
        <Link><href>passerelle_3d.glb</href></Link>
      </Model>
    </Placemark>
  </Document>
</kml>
"""
    kml_path = os.path.join(tmp, "doc.kml")
    with open(kml_path, "w", encoding="utf-8") as f:
        f.write(kml)
    with zipfile.ZipFile(chemin_kmz, "w", compression=zipfile.ZIP_DEFLATED) as kmz:
        kmz.write(kml_path, arcname="doc.kml")
        kmz.write(glb_local, arcname="passerelle_3d.glb")
        kmz.write(obj_local, arcname="passerelle_3d.obj")
        mtl = obj_local.replace(".obj", ".mtl")
        if os.path.exists(mtl):
            kmz.write(mtl, arcname="passerelle_3d.mtl")
    print("Export KMZ termine:", chemin_kmz, "(P1 = %.6f N, %.6f E)" % (lat_p1, lon_p1))


if __name__ == "__main__":
    pv.OFF_SCREEN = True
    mnt, interp, orig, (x1, y1) = charger_mnt_geotiff(CHEMIN_MNT_TIF)
    print("MNT:", mnt.n_points, "points, X 0..%.1f Y 0..%.1f Z %.1f..%.1f" % (
        x1[-1]-x1[0], y1[-1]-y1[0], float(np.min(mnt.points[:,2])), float(np.max(mnt.points[:,2]))))

    tex = pv.read_texture(CHEMIN_TEXTURE_GE) if os.path.exists(CHEMIN_TEXTURE_GE) else None
    if tex is not None:
        corners = np.array([
            [x1[0], y1[0]], [x1[-1], y1[0]], [x1[-1], y1[-1]], [x1[0], y1[-1]]
        ])
        img = tex.to_array(); h, w = img.shape[:2]
        px = np.array([[0, h], [w, h], [w, 0], [0, 0]], dtype=float)
        mnt, rmse_ge, rapport_outliers = projeter_texture_google_earth(
            mnt, tex, corners, px,
            seuil_px=SEUIL_ERR_PX, seuil_m=SEUIL_ERR_M,
            refitter_sans_outliers=REFITTER_SANS_OUTLIERS)
        print("Texture GE projetee (RMSE %.2f px / %.2f m, %d outlier(s))" % (
            rmse_ge["rmse_px"], rmse_ge["rmse_m"], len(rapport_outliers["indices_outliers"])))
    else:
        print("Texture GE absente -> MNT sans texture")

    piles, tab, convoy, labels, texts = construire(interp)
    profil_data = calculer_et_afficher_profil_en_long(
        interpolateur_z=interp,
        p1_xy_rel=(0.0, 0.0),
        nb_echantillons_profil=300,
        chemin_image_profil=os.path.join(BASE, "profil_en_long_P1_P15.png"),
    )
    exporter_profil_en_long_csv(
        profil_data=profil_data,
        p1_xy_rel=(0.0, 0.0),
        origine_xy=orig,
        chemin_csv=CHEMIN_EXPORT_CSV_PROFIL,
    )
    z_p1 = float(interp([[0.0, 0.0]])[0]) + HAUTEUR_GARDE_SOL
    exporter_passerelle_kmz(
        piles=piles, tablier=tab, convoi=convoy,
        p1_xy_abs=(orig[0], orig[1]), z_p1_m=z_p1,
        epsg_source=EPSG_MNT, chemin_kmz=CHEMIN_EXPORT_KMZ,
        altitude_mode=ALTITUDE_MODE_KML,
    )

    p = pv.Plotter(off_screen=True, window_size=(1500, 900))
    construire_amenagement_complet(p, mnt, tex, interp, p1_xy_rel=(0.0, 0.0))
    p.add_point_labels(labels, texts, font_size=11, text_color="white", shape_color="black", shape_opacity=0.6)
    p.add_axes(); p.show_grid()
    p.export_gltf(GLB, inline_data=True, rotate_scene=True, save_normals=True)
    print("GLB exporte:", GLB, os.path.getsize(GLB)//1024, "Ko")
