#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
2024-12-02 14:54:00
@author: janmejoyarch
@hostname: suitpoc1

DESCRIPTION
"""
import glob
import os
import numpy as np
from astropy.io import fits
import matplotlib.pyplot as plt

def stack(files, operation=None):
    ls=[]
    for file in files:
        data=fits.open(file)[0].data
        ls.append(data)
    arr= np.array(ls)
    if operation=='mean':
        output= np.mean(arr, axis=0)
    elif operation=='median':
        output= np.median(arr, axis=0)
    else:
        output=arr
    return output

if __name__=='__main__':
    PLOT=False
    data_path='/home/janmejoyarch/sftp_drive/suit_data/level0fits/2024/12/01/'
    ftr_name= 'NB07'
    sav= '/home/janmejoyarch/Dropbox/Janmejoy_SUIT_Dropbox/photometry/\
stellar_photometry_focus/stellar_observation_analyzer/data/processed'
    
    subfiles=sorted(glob.glob(os.path.join(data_path,f'starcal1/*{ftr_name}.fits')))
    darkfiles=sorted(glob.glob(os.path.join(data_path,f'opendark/*{ftr_name}.fits')))
    master_dark= stack(darkfiles, 'median')
    s=50
    blocks= len(subfiles)//s
    for i in range(blocks-1):
        filelist= subfiles[s*i: s*(i+1)]
        subs_stack= stack(filelist, 'mean')
        corrected= subs_stack-master_dark
        print(i)
        fits.writeto(os.path.join(sav, f'{i}.fits'), corrected, overwrite=True)
    if PLOT:
        plt.imshow(subs_stack-master_dark, cmap='gist_heat', origin='lower'); plt.show()
