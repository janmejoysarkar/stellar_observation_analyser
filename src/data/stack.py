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
        hdul= fits.open(file)
        data=hdul[0].data
        ls.append(data)
    arr= np.array(ls)
    if operation=='mean':
        output= np.mean(arr, axis=0)
    elif operation=='median':
        output= np.median(arr, axis=0)
    else:
        output=arr
    head= hdul[0].header
    return output, head

if __name__=='__main__':
    PLOT=False
    DARK_CORRECTION=False
    date="12/04" 
    data_path=f'/home/janmejoyarch/sftp_drive/suit_data/level1fits/2024/{date}'
    ftr_name= 'NB07'
    project_path=os.path.abspath("../..")
    sav= os.path.join(project_path, f"data/processed/{date}")
    if not os.path.exists(sav):
        os.makedirs(sav)
    subfiles=sorted(glob.glob(os.path.join(data_path,f'starcal1/*{ftr_name}.fits')))
    s=20
    blocks= len(subfiles)//s
    for i in range(blocks-1):
        filelist= subfiles[s*i: s*(i+1)]
        subs_stack, hdr= stack(filelist, 'median')
        print(i)
        fits.writeto(os.path.join(sav, f'stack_{s}_{os.path.basename(filelist[-1])}'), subs_stack, header= hdr, overwrite=True)
    if PLOT:
        plt.imshow(subs_stack-master_dark, cmap='gist_heat', origin='lower'); plt.show()
