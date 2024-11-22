#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
2024-11-22 10:52:21
@author: janmejoyarch
@hostname: suitpoc1

DESCRIPTION

This code is prepared to automatically detect star centroid,
compute shifts with respect to one star image and add the images
after co-registering.

"""
from astropy.io import fits
from astropy.stats import sigma_clipped_stats
import numpy as np
import matplotlib.pyplot as plt
from photutils.detection import DAOStarFinder
import os
import glob
from scipy.ndimage import shift

def detect(array, std):
    '''
    array: Input array for star centroid detection.
    Must be background subtracted.:with
    '''
    daofind= DAOStarFinder(fwhm= 5, threshold= 4*std)
    source= daofind(array)
    if source is not None:
        # Find star with lowest magnitude
        idx= np.nanargmin(source['mag'])
        pos= np.transpose((source[idx]['xcentroid'], source[idx]['ycentroid']))
        #print('Pos:', pos, 'Mag:', source[idx]['mag'])
    else:
        print("No sources detected")
    return pos

def validation(name):
    '''
    ###Validation ###
    This validation code was written to validate if the centroids are properly
    detected.

    This function is under development
    '''
    position= np.loadtxt(os.path.join(proj_path, 'data/external/\
dither_values/dith_2024-09-19_NB07.txt'))
    position +=160
    diff= centroids-position
    plt.figure()
    plt.hist(diff[:,0], range= (-2, 2), bins= 100, label= 'x')
    plt.hist(diff[:,1], range= (-2, 2), bins= 100, alpha=0.5, label='y')
    plt.legend()
    plt.xlabel("Offset")
    plt.ylabel("Number")
    plt.title(name)
    plt.show()

if __name__=='__main__':
    ftr_name="NB07"
    proj_path= '/home/janmejoyarch/Dropbox/Janmejoy_SUIT_Dropbox/\
photometry/stellar_photometry_focus/stellar_observation_analyzer'
    ### USER-DEFINED ###
    PLOT, SAVE= True, True
    sav= os.path.join(proj_path, 'data/processed/')
    filelist= sorted(glob.glob(os.path.join(proj_path, f'data/raw/{ftr_name}/*.fits')))[100:130]
    ####################
    
    first_image= fits.open(filelist[0])[0].data # Ref Image
    bg_mean,bg_median, bg_std= sigma_clipped_stats(first_image, sigma=3.0)
    first_image -= bg_median
    # Star position in first image of series
    x1, y1= detect(first_image, bg_std)
    
    x_shift_ls, y_shift_ls=[], []
    for file in filelist[1:]:
        data= fits.open(file)[0].data
        bg_mean,bg_median, bg_std= sigma_clipped_stats(data, sigma=3.0) #bg stats
        data -= bg_median # Remove bg
        x, y= detect(data, bg_std) # Detect star centroid
        x_shift, y_shift= x1-x, y1-y # Compute shifts wrt first_image
        print(os.path.basename(file), end=', ')
        print(x_shift, y_shift)
        x_shift_ls.append(x_shift)
        y_shift_ls.append(y_shift)
        # Adding after co-registering.
        first_image= first_image+shift(data, shift=(y_shift, x_shift))
    if SAVE: fits.writeto(os.path.join(sav, 'file.fits'), first_image, overwrite=True)
    if PLOT:
        # View stacked image
        plt.figure()
        plt.imshow(first_image, origin='lower')
        plt.show()
