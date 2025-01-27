#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
2025-01-26 22:25:19
@author: janmejoyarch
@hostname: suitpoc1

DESCRIPTION
"""
from astropy.io import fits
from astropy.stats import sigma_clipped_stats
import numpy as np
import matplotlib.pyplot as plt
from photutils.detection import DAOStarFinder
from photutils.centroids import centroid_2dg, centroid_sources
import os
import glob

def pos_dict(date):
    pos= {"12/09":(527, 1065),
          "12/08":(1543, 1538),
          "12/07":(512, 492)
          }
    return(pos[date])
if __name__ == "__main__":
    date="12/07"
    PLOT=False
    filelist= sorted(glob.glob(f"/home/janmejoyarch/sftp_drive/suit_data/level1fits/2024/{date}/starcal1/*NB07.fits"))[::9]
    project_path=os.path.abspath('..') 
    x_init, y_init= pos_dict(date) 
    box_size= 31
    centroid_ls=[]
    time_ls=[]
    for filepath in filelist:
        with fits.open(filepath) as hdul:
            image= hdul[0].data
        bg_mean, bg_median, bg_std= sigma_clipped_stats(image, sigma=3.0)
        image -= bg_median
        image[image>10*bg_std]=0 #10 sigma clipping
        x, y = centroid_sources(image, x_init, y_init, box_size, centroid_func=centroid_2dg)
        centroid_ls.append((x[0],y[0]))
        time_ls.append(hdul[0].header['T_OBS'].split(".")[0].split("T")[1])
        print(os.path.basename(filepath), x, y)
        if PLOT:
            plt.figure()
            plt.imshow(image[y_init-box_size:y_init+box_size, x_init-box_size:x_init+box_size], origin='lower', vmin=0, vmax=bg_median+2*bg_std)
            plt.scatter(box_size-x_init+x, box_size-y_init+y, marker='x', color='red')
            plt.show()
    centroid_ls=np.array(centroid_ls)
    mean_x, mean_y= np.mean(centroid_ls[:,0]), np.mean(centroid_ls[:,1])
    std_x, std_y= np.std(centroid_ls[:,0]), np.std(centroid_ls[:,1])
    print("MeanX StdX MeanY StdY")
    print(round(mean_x, 1), round(std_x, 1), round(mean_y, 1), round(std_y, 1))
   
   
    fig, ax1= plt.subplots(figsize=(8,5))
    ax2= ax1.twinx()
    ax1.plot(time_ls, centroid_ls[:,0], 'x-', color='blue')
    ax1.set_ylabel("X (Pixel)", color='blue')
    ax1.tick_params(axis='y', labelcolor="blue")
    ax1.tick_params(axis='x', labelrotation= 45)
    ax2.plot(time_ls, centroid_ls[:,1], 'x-', color='red')
    ax2.set_ylabel("Y (Stage)", color='red')
    ax2.tick_params(axis='y', labelcolor="red")
    fig.suptitle(date)
    plt.tight_layout()
    plt.savefig(os.path.join(project_path, "products", f"{date.replace('/','-')}.png"), dpi=300)
    plt.show()
