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
from photutils.centroids import centroid_2dg, centroid_sources, centroid_com
import os
import glob

def pos_dict(date):
    pos= {"12/09":(527, 1065),
          "12/08":(1543, 1538),
          "12/07":(512, 492),
          "12/06":(1006, 1545),
          "12/05":(513, 1015),
          "12/04":(1812, 750),
          "12/03":(1567, 482)
          }
    return(pos[date])
if __name__ == "__main__":
    date="12/03"
    PLOT=True
    project_path=os.path.abspath('..') 
    filelist=sorted(glob.glob(f"{project_path}/data/processed/{date}/*"))
    #filelist= sorted(glob.glob(f"/home/janmejoyarch/sftp_drive/suit_data/level1fits/2024/{date}/starcal1/*NB07.fits"))[::9]
    x_init, y_init= pos_dict(date) 
    size= 31
    centroid_ls=[]
    time_ls=[]
    for filepath in filelist:
        with fits.open(filepath) as hdul:
            image= hdul[0].data
        bg_mean, bg_median, bg_std= sigma_clipped_stats(image, sigma=3.0)
        image -= bg_median
        image[image>10*bg_std]=0 #12 sigma clipping
        x, y = centroid_sources(image, x_init, y_init, box_size=size, centroid_func=centroid_2dg)
        centroid_ls.append((x[0],y[0]))
        time_ls.append(hdul[0].header['T_OBS'].split(".")[0].split("T")[1])
        print(os.path.basename(filepath), x, y)
        if PLOT:
            plt.figure()
            plt.imshow(image[y_init-size:y_init+size, x_init-size:x_init+size], origin='lower', vmin=0, vmax=bg_median+2*bg_std)
            plt.scatter(size-x_init+x, size-y_init+y, marker='x', color='red')
            plt.show()
        x_init, y_init= int(x[0]), int(y[0]) #update init values for moving star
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
    fig.suptitle(f"Date:2024/{date} | MeanX:{round(mean_x, 1)}, StdX:{round(std_x, 1)}, MeanY:{round(mean_y, 1)} , StdY:{round(std_y,1)}")
    plt.tight_layout()
    plt.savefig(os.path.join(project_path, "products", f"{date.replace('/','-')}.png"), dpi=300)
    plt.show()
