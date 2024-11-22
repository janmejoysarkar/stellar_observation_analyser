#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
2024-11-21 13:48:13
@author: janmejoyarch
@hostname: suitpoc1

DESCRIPTION
- Made to calculate star centroid.
"""

from astropy.io import fits
import numpy as np
import os
from scipy.ndimage import center_of_mass
import matplotlib.pyplot as plt
from astropy.convolution import convolve
from astropy.convolution import Box2DKernel

if __name__=='__main__':
    PLOT=True
    proj_path= '/home/janmejoyarch/Dropbox/Janmejoy_SUIT_Dropbox/\
photometry/stellar_photometry_focus/stellar_observation_analyzer'
    datafile= os.path.join(proj_path, 'data/raw/NB01.fits')
    # Open data
    data= fits.open(datafile)[0].data
    # Remove bg
    data -= np.median(data[:20])
    # Boxcar to remove hot pixels
    data= convolve(data, Box2DKernel(3))
    # Get max px- possibly PSF center
    row, col= np.where(np.max(data)==data)
    row,col= row[0], col[0]
    # Size of crop box
    s=5
    data_crop= data[row-s:row+s, col-s:col+s]
    if PLOT:
        plt.imshow(data, origin='lower')
        plt.show()
    print("Theoretical: 160, 160")
    # Centroid finding
    centroid=center_of_mass(data_crop)
    # Centroid position
    print(centroid[0]+row-s, centroid[1]+col-s)
